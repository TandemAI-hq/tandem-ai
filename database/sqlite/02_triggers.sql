CREATE TRIGGER trg_proposal_check_project_open
BEFORE INSERT ON Proposal
FOR EACH ROW
WHEN (SELECT status FROM Project WHERE project_id = NEW.project_id) <> 'Open'
BEGIN
    SELECT RAISE(ABORT, 'Proposals can only be submitted for open projects');
END;

CREATE TRIGGER trg_assignment_after_insert
AFTER INSERT ON Assignment
FOR EACH ROW
BEGIN
    UPDATE Project
       SET status = 'In Progress'
     WHERE project_id = NEW.project_id;

    UPDATE Proposal
       SET status = 'Accepted'
     WHERE proposal_id = NEW.proposal_id;

    UPDATE Proposal
       SET status = 'Rejected'
     WHERE project_id = NEW.project_id
       AND proposal_id <> NEW.proposal_id
       AND status = 'Pending';
END;

CREATE TRIGGER trg_payment_after_insert
AFTER INSERT ON Payment
FOR EACH ROW
BEGIN
    UPDATE Assignment
       SET amount_paid = (SELECT ROUND(COALESCE(SUM(amount), 0), 2)
                            FROM Payment
                           WHERE assignment_id = NEW.assignment_id
                             AND status = 'Completed')
     WHERE assignment_id = NEW.assignment_id;

    UPDATE Assignment
       SET payment_status = CASE
               WHEN amount_paid <= 0 THEN 'Unpaid'
               WHEN ROUND(amount_paid, 2) >= ROUND(agreed_amount, 2) THEN 'Paid'
               ELSE 'Partially Paid'
           END
     WHERE assignment_id = NEW.assignment_id;
END;

CREATE TRIGGER trg_review_check_project_completed
BEFORE INSERT ON Review
FOR EACH ROW
WHEN (SELECT status FROM Project WHERE project_id = NEW.project_id) <> 'Completed'
BEGIN
    SELECT RAISE(ABORT, 'Reviews can only be left on completed projects');
END;
