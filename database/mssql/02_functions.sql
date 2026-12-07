CREATE OR ALTER FUNCTION dbo.fn_platform_fee (@amount DECIMAL(12,2))
RETURNS DECIMAL(12,2)
AS
BEGIN
    RETURN ROUND(@amount * 0.10, 2);
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_freelancer_avg_rating (@freelancer_id INT)
RETURNS DECIMAL(4,2)
AS
BEGIN
    DECLARE @average DECIMAL(4,2);

    SELECT @average = AVG(r.rating * 1.0)
      FROM dbo.Review r
      JOIN dbo.Assignment a ON a.project_id = r.project_id
      JOIN dbo.Proposal p ON p.proposal_id = a.proposal_id
     WHERE p.freelancer_id = @freelancer_id
       AND r.direction = 'ClientToFreelancer';

    RETURN ISNULL(@average, 0);
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_project_outstanding (@project_id INT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @outstanding DECIMAL(12,2);

    SELECT @outstanding = agreed_amount - amount_paid
      FROM dbo.Assignment
     WHERE project_id = @project_id;

    RETURN ISNULL(@outstanding, 0);
END;
GO

CREATE OR ALTER FUNCTION dbo.fn_freelancer_total_earnings (@freelancer_id INT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @paid DECIMAL(12,2);

    SELECT @paid = SUM(a.amount_paid)
      FROM dbo.Assignment a
      JOIN dbo.Proposal p ON p.proposal_id = a.proposal_id
     WHERE p.freelancer_id = @freelancer_id;

    SET @paid = ISNULL(@paid, 0);
    RETURN @paid - dbo.fn_platform_fee(@paid);
END;
GO
