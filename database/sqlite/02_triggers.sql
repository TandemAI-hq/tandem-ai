CREATE TRIGGER trg_proposal_check_project_open
BEFORE INSERT ON Proposal
FOR EACH ROW
WHEN (SELECT status FROM Project WHERE project_id = NEW.project_id) <> 'Open'
BEGIN
    SELECT RAISE(ABORT, 'Proposals can only be submitted for open projects');
END;
