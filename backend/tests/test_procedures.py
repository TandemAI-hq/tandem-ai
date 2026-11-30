import pytest

from app import db
from app import procedures as sp
from tests.conftest import (
    make_assignment, make_client, make_freelancer, make_payment, make_project,
    make_proposal, set_project_status,
)

FUTURE = "2099-12-31"


def _count(conn, table):
    return db.query_one(conn, f"SELECT COUNT(*) AS n FROM {table}")["n"]


def _row(conn, table, key, value):
    return db.query_one(conn, f"SELECT * FROM {table} WHERE {key} = ?", (value,))


def _assigned(conn, bid=1000.0):
    """A client, a freelancer and an in-progress project. Returns their ids."""
    client_id = make_client(conn)
    freelancer_id = make_freelancer(conn)
    project_id = make_project(conn, client_id)
    proposal_id = make_proposal(conn, project_id, freelancer_id, bid)
    assignment_id = make_assignment(conn, proposal_id)
    return client_id, freelancer_id, project_id, proposal_id, assignment_id


# --- functions ---------------------------------------------------------------

def test_platform_fee_is_ten_percent_rounded():
    assert sp.fn_platform_fee(1000.0) == 100.0
    assert sp.fn_platform_fee(333.33) == 33.33


def test_functions_return_zero_for_new_freelancer(conn):
    freelancer_id = make_freelancer(conn)
    assert sp.fn_freelancer_avg_rating(conn, freelancer_id) == 0.0
    assert sp.fn_freelancer_total_earnings(conn, freelancer_id) == 0.0


def test_project_outstanding_is_zero_without_assignment(conn):
    project_id = make_project(conn, make_client(conn))
    assert sp.fn_project_outstanding(conn, project_id) == 0.0


def test_rating_earnings_and_outstanding_for_active_freelancer(conn):
    _, freelancer_id, project_id, _, assignment_id = _assigned(conn)
    make_payment(conn, assignment_id, 400.0)
    make_payment(conn, assignment_id, 50.0, status="Pending")
    set_project_status(conn, project_id, "Completed")
    db.execute(conn, "INSERT INTO Review (project_id, direction, rating) VALUES (?, 'ClientToFreelancer', 4)", (project_id,))
    # A review written BY the freelancer must not count towards their own rating.
    db.execute(conn, "INSERT INTO Review (project_id, direction, rating) VALUES (?, 'FreelancerToClient', 1)", (project_id,))
    conn.commit()

    assert sp.fn_freelancer_avg_rating(conn, freelancer_id) == 4.0
    assert sp.fn_freelancer_total_earnings(conn, freelancer_id) == 360.0
    assert sp.fn_project_outstanding(conn, project_id) == 600.0


# --- sp_register_project -----------------------------------------------------

def test_register_project_creates_project_and_skills(conn):
    client_id = make_client(conn)
    project_id = sp.sp_register_project(conn, client_id, "Churn model", "Predict churn", 1, 1500.0, FUTURE, [1, 2])
    project = _row(conn, "Project", "project_id", project_id)
    assert (project["status"], project["budget"], project["client_id"]) == ("Open", 1500.0, client_id)
    assert _count(conn, "ProjectSkill") == 2


def test_register_project_requires_at_least_one_skill(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError, match="at least one skill"):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, FUTURE, [])
    assert _count(conn, "Project") == 0


def test_register_project_unknown_skill_rolls_back(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, FUTURE, [1, 9999])
    assert _count(conn, "Project") == 0
    assert _count(conn, "ProjectSkill") == 0


def test_register_project_unknown_service_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 9999, 1500.0, FUTURE, [1])
    assert _count(conn, "Project") == 0


def test_register_project_duplicate_skill_ids_deduplicated(conn):
    client_id = make_client(conn)
    sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, FUTURE, [1, 1, 2])
    assert _count(conn, "ProjectSkill") == 2


def test_register_project_deadline_in_past_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError, match="deadline"):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, "2020-01-01", [1])
    assert _count(conn, "Project") == 0


def test_register_project_blank_title_or_bad_budget_rejected(conn):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "   ", "D", 1, 1500.0, FUTURE, [1])
    with pytest.raises(db.DbRuleError):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 0, FUTURE, [1])
    assert _count(conn, "Project") == 0


# --- proposals ---------------------------------------------------------------

def test_submit_proposal_creates_pending_proposal(conn):
    project_id = make_project(conn, make_client(conn))
    freelancer_id = make_freelancer(conn)
    proposal_id = sp.sp_submit_proposal(conn, project_id, freelancer_id, 900.0, 10, "Hello")
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Pending"


def test_submit_proposal_unknown_project_is_not_found(conn):
    with pytest.raises(db.NotFoundError):
        sp.sp_submit_proposal(conn, 9999, make_freelancer(conn), 900.0, 10, "Hello")


def test_submit_proposal_twice_rejected(conn):
    project_id = make_project(conn, make_client(conn))
    freelancer_id = make_freelancer(conn)
    sp.sp_submit_proposal(conn, project_id, freelancer_id, 900.0, 10, "Hello")
    with pytest.raises(db.DbRuleError, match="already submitted"):
        sp.sp_submit_proposal(conn, project_id, freelancer_id, 800.0, 10, "Again")


def test_accept_proposal_creates_assignment_with_fee(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    proposal_id = make_proposal(conn, project_id, make_freelancer(conn), 1234.5)
    assignment_id = sp.sp_accept_proposal(conn, proposal_id, client_id)
    assignment = _row(conn, "Assignment", "assignment_id", assignment_id)
    assert (assignment["agreed_amount"], assignment["platform_fee"]) == (1234.5, 123.45)
    assert _row(conn, "Project", "project_id", project_id)["status"] == "In Progress"
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Accepted"


def test_accept_proposal_by_other_client_is_not_owner(conn):
    project_id = make_project(conn, make_client(conn))
    proposal_id = make_proposal(conn, project_id, make_freelancer(conn))
    with pytest.raises(db.NotOwnerError):
        sp.sp_accept_proposal(conn, proposal_id, make_client(conn))
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Pending"
    assert _count(conn, "Assignment") == 0


def test_accept_second_proposal_rejected(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    first = make_proposal(conn, project_id, make_freelancer(conn))
    second = make_proposal(conn, project_id, make_freelancer(conn))
    sp.sp_accept_proposal(conn, first, client_id)
    with pytest.raises(db.DbRuleError):
        sp.sp_accept_proposal(conn, second, client_id)
    assert _count(conn, "Assignment") == 1


def test_withdraw_only_own_pending_proposal(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    owner = make_freelancer(conn)
    proposal_id = make_proposal(conn, project_id, owner)

    with pytest.raises(db.NotOwnerError):
        sp.sp_withdraw_proposal(conn, proposal_id, make_freelancer(conn))
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Pending"

    sp.sp_withdraw_proposal(conn, proposal_id, owner)
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Withdrawn"

    with pytest.raises(db.DbRuleError, match="pending"):
        sp.sp_withdraw_proposal(conn, proposal_id, owner)


# --- payments ----------------------------------------------------------------

def test_record_payment_updates_assignment(conn):
    *_, assignment_id = _assigned(conn)
    payment_id = sp.sp_record_payment(conn, assignment_id, 250.0, "Card")
    assert _row(conn, "Payment", "payment_id", payment_id)["status"] == "Completed"
    assert _row(conn, "Assignment", "assignment_id", assignment_id)["payment_status"] == "Partially Paid"


def test_overpayment_rejected(conn):
    *_, assignment_id = _assigned(conn)
    with pytest.raises(db.DbRuleError, match="outstanding"):
        sp.sp_record_payment(conn, assignment_id, 1000.01, "Card")
    assert _count(conn, "Payment") == 0


def test_instalments_sum_exactly_to_paid(conn):
    _, _, project_id, _, assignment_id = _assigned(conn)
    for amount in (333.33, 333.33, 333.34):
        sp.sp_record_payment(conn, assignment_id, amount, "Card")
    assignment = _row(conn, "Assignment", "assignment_id", assignment_id)
    assert assignment["payment_status"] == "Paid"
    assert assignment["amount_paid"] == 1000.0
    assert sp.fn_project_outstanding(conn, project_id) == 0.0
    with pytest.raises(db.DbRuleError):
        sp.sp_record_payment(conn, assignment_id, 0.01, "Card")


def test_payment_on_cancelled_project_rejected(conn):
    _, _, project_id, _, assignment_id = _assigned(conn)
    set_project_status(conn, project_id, "Cancelled")
    with pytest.raises(db.DbRuleError, match="in progress or completed"):
        sp.sp_record_payment(conn, assignment_id, 100.0, "Card")


def test_payment_allowed_after_completion(conn):
    _, _, project_id, _, assignment_id = _assigned(conn)
    set_project_status(conn, project_id, "Completed")
    assert sp.sp_record_payment(conn, assignment_id, 100.0, "PayPal") > 0


def test_payment_with_bad_amount_or_method_rejected(conn):
    *_, assignment_id = _assigned(conn)
    with pytest.raises(db.DbRuleError):
        sp.sp_record_payment(conn, assignment_id, 0, "Card")
    with pytest.raises(db.DbRuleError):
        sp.sp_record_payment(conn, assignment_id, 10.0, "Cheque")
    assert _count(conn, "Payment") == 0


# --- completing and cancelling ----------------------------------------------

def test_complete_project_by_owner_sets_dates(conn):
    client_id, _, project_id, _, assignment_id = _assigned(conn)
    sp.sp_complete_project(conn, project_id, "client", client_id)
    project = _row(conn, "Project", "project_id", project_id)
    assert project["status"] == "Completed"
    assert project["completed_date"] is not None
    assert _row(conn, "Assignment", "assignment_id", assignment_id)["end_date"] is not None


def test_complete_requires_in_progress(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    with pytest.raises(db.DbRuleError, match="in progress"):
        sp.sp_complete_project(conn, project_id, "client", client_id)


def test_complete_by_other_client_is_not_owner_but_admin_allowed(conn):
    _, _, project_id, _, _ = _assigned(conn)
    with pytest.raises(db.NotOwnerError):
        sp.sp_complete_project(conn, project_id, "client", make_client(conn))
    sp.sp_complete_project(conn, project_id, "admin", None)
    assert _row(conn, "Project", "project_id", project_id)["status"] == "Completed"


def test_client_cancels_open_project_and_pending_proposals_are_rejected(conn):
    client_id = make_client(conn)
    project_id = make_project(conn, client_id)
    proposal_id = make_proposal(conn, project_id, make_freelancer(conn))
    sp.sp_cancel_project(conn, project_id, "client", client_id)
    assert _row(conn, "Project", "project_id", project_id)["status"] == "Cancelled"
    assert _row(conn, "Proposal", "proposal_id", proposal_id)["status"] == "Rejected"


def test_client_cannot_cancel_in_progress_but_admin_can(conn):
    client_id, _, project_id, _, assignment_id = _assigned(conn)
    make_payment(conn, assignment_id, 200.0)
    with pytest.raises(db.DbRuleError):
        sp.sp_cancel_project(conn, project_id, "client", client_id)
    assert _row(conn, "Project", "project_id", project_id)["status"] == "In Progress"

    sp.sp_cancel_project(conn, project_id, "admin", None)
    assert _row(conn, "Project", "project_id", project_id)["status"] == "Cancelled"
    # No refunds: the payment already made stays as it is.
    assert _row(conn, "Assignment", "assignment_id", assignment_id)["amount_paid"] == 200.0


def test_cancel_completed_project_rejected_even_for_admin(conn):
    _, _, project_id, _, _ = _assigned(conn)
    set_project_status(conn, project_id, "Completed")
    with pytest.raises(db.DbRuleError):
        sp.sp_cancel_project(conn, project_id, "admin", None)


# --- matching and reports ----------------------------------------------------

def test_find_freelancers_ranks_by_matched_skills_then_rating(conn):
    client_id = make_client(conn)
    both = make_freelancer(conn, "Both Skills", skill_ids=[1, 2])
    one = make_freelancer(conn, "One Skill", skill_ids=[1])
    make_freelancer(conn, "No Match", skill_ids=[3])
    make_freelancer(conn, "Inactive", skill_ids=[1, 2], is_active=0)
    project_id = make_project(conn, client_id, skill_ids=[1, 2])

    matches = sp.sp_find_freelancers_by_skills(conn, project_id)

    assert [m["freelancer_id"] for m in matches] == [both, one]
    assert (matches[0]["matched_skills"], matches[0]["required_skills"]) == (2, 2)
    assert matches[1]["matched_skills"] == 1
    assert matches[0]["avg_rating"] == 0.0
    assert set(matches[0]) >= {"full_name", "headline", "hourly_rate"}


def test_revenue_report_totals_completed_payments_in_range(conn):
    *_, assignment_id = _assigned(conn)
    make_payment(conn, assignment_id, 400.0)            # dated 2026-03-01
    make_payment(conn, assignment_id, 100.0, "Failed")  # must not count

    report = sp.sp_revenue_report(conn, "2026-01-01", "2026-12-31")
    assert (report["payment_count"], report["total_payments"], report["platform_revenue"]) == (1, 400.0, 40.0)
    assert report["by_month"] == [{"month": "2026-03", "total_payments": 400.0, "platform_revenue": 40.0}]

    # The end date is inclusive even though payments carry a time of day.
    assert sp.sp_revenue_report(conn, "2026-03-01", "2026-03-01")["payment_count"] == 1


def test_revenue_report_empty_range(conn):
    report = sp.sp_revenue_report(conn, "2020-01-01", "2020-12-31")
    assert (report["payment_count"], report["total_payments"], report["platform_revenue"]) == (0, 0.0, 0.0)
    assert report["by_month"] == []


def test_freelancer_report_for_new_freelancer_has_zero_summary(conn):
    freelancer_id = make_freelancer(conn, "New Person")
    report = sp.sp_freelancer_report(conn, freelancer_id)
    assert report["freelancer"]["full_name"] == "New Person"
    assert report["summary"]["proposals_sent"] == 0
    assert report["summary"]["total_earned"] == 0
    assert (report["skills"], report["services"], report["assignments"], report["reviews"]) == ([], [], [], [])


def test_freelancer_report_unknown_freelancer_is_not_found(conn):
    with pytest.raises(db.NotFoundError):
        sp.sp_freelancer_report(conn, 9999)


def test_freelancer_report_lists_assignments_and_reviews(conn):
    _, freelancer_id, project_id, _, assignment_id = _assigned(conn)
    make_payment(conn, assignment_id, 1000.0)
    set_project_status(conn, project_id, "Completed")
    db.execute(conn, "INSERT INTO Review (project_id, direction, rating, comment) VALUES (?, 'ClientToFreelancer', 5, 'Top')", (project_id,))
    conn.commit()
    report = sp.sp_freelancer_report(conn, freelancer_id)
    assert report["summary"]["projects_completed"] == 1
    assert len(report["assignments"]) == 1 and report["assignments"][0]["project_id"] == project_id
    assert len(report["reviews"]) == 1 and report["reviews"][0]["rating"] == 5


@pytest.mark.parametrize("deadline", ["zzz", "9999", "2027-13-45", "2027-06-30T00:00:00", ""])
def test_register_project_deadline_must_be_a_real_date(conn, deadline):
    client_id = make_client(conn)
    with pytest.raises(db.DbRuleError, match="deadline"):
        sp.sp_register_project(conn, client_id, "T", "D", 1, 1500.0, deadline, [1])
    assert _count(conn, "Project") == 0
