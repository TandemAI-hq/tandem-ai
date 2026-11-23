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

CREATE TRIGGER trg_review_check_project_completed
BEFORE INSERT ON Review
FOR EACH ROW
WHEN (SELECT status FROM Project WHERE project_id = NEW.project_id) <> 'Completed'
BEGIN
    SELECT RAISE(ABORT, 'Reviews can only be left on completed projects');
END;
