CREATE OR ALTER TRIGGER dbo.trg_proposal_check_project_open
ON dbo.Proposal
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1
                 FROM inserted i
                 JOIN dbo.Project p ON p.project_id = i.project_id
                WHERE p.status <> 'Open')
    BEGIN
        ;THROW 50001, 'Proposals can only be submitted for open projects', 1;
    END
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_assignment_after_insert
ON dbo.Assignment
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE p
       SET p.status = 'In Progress'
      FROM dbo.Project p
      JOIN inserted i ON i.project_id = p.project_id;

    UPDATE pr
       SET pr.status = 'Accepted'
      FROM dbo.Proposal pr
      JOIN inserted i ON i.proposal_id = pr.proposal_id;

    UPDATE pr
       SET pr.status = 'Rejected'
      FROM dbo.Proposal pr
      JOIN inserted i ON i.project_id = pr.project_id
     WHERE pr.proposal_id <> i.proposal_id
       AND pr.status = 'Pending';
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_payment_after_insert
ON dbo.Payment
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE a
       SET a.amount_paid = ISNULL((SELECT SUM(p.amount)
                                     FROM dbo.Payment p
                                    WHERE p.assignment_id = a.assignment_id
                                      AND p.status = 'Completed'), 0)
      FROM dbo.Assignment a
     WHERE a.assignment_id IN (SELECT assignment_id FROM inserted);

    UPDATE a
       SET a.payment_status = CASE
               WHEN a.amount_paid <= 0 THEN 'Unpaid'
               WHEN a.amount_paid >= a.agreed_amount THEN 'Paid'
               ELSE 'Partially Paid'
           END
      FROM dbo.Assignment a
     WHERE a.assignment_id IN (SELECT assignment_id FROM inserted);
END;
GO

CREATE OR ALTER TRIGGER dbo.trg_review_check_project_completed
ON dbo.Review
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;

    IF EXISTS (SELECT 1
                 FROM inserted i
                 JOIN dbo.Project p ON p.project_id = i.project_id
                WHERE p.status <> 'Completed')
    BEGIN
        ;THROW 50002, 'Reviews can only be left on completed projects', 1;
    END
END;
GO
