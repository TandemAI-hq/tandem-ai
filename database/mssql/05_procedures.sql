CREATE OR ALTER PROCEDURE dbo.sp_register_project
    @client_id INT,
    @title NVARCHAR(200),
    @description NVARCHAR(4000),
    @service_id INT,
    @budget DECIMAL(12,2),
    @deadline DATE,
    @skill_ids NVARCHAR(MAX),
    @project_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @today DATE = CAST(GETDATE() AS DATE);
    SET @title = LTRIM(RTRIM(ISNULL(@title, '')));
    SET @description = LTRIM(RTRIM(ISNULL(@description, '')));

    DECLARE @skills TABLE (skill_id INT PRIMARY KEY);
    INSERT INTO @skills (skill_id)
    SELECT DISTINCT TRY_CAST(LTRIM(RTRIM(value)) AS INT)
      FROM STRING_SPLIT(ISNULL(@skill_ids, ''), ',')
     WHERE TRY_CAST(LTRIM(RTRIM(value)) AS INT) IS NOT NULL;

    IF @title = ''
        THROW 50010, 'A project needs a title', 1;
    IF @description = ''
        THROW 50011, 'A project needs a description', 1;
    IF @budget IS NULL OR @budget <= 0
        THROW 50012, 'The budget must be greater than zero', 1;
    IF @deadline IS NULL OR @deadline <= @today
        THROW 50013, 'The deadline must be a date in the future', 1;
    IF NOT EXISTS (SELECT 1 FROM @skills)
        THROW 50014, 'Choose at least one skill the project requires', 1;
    IF NOT EXISTS (SELECT 1 FROM dbo.AIService WHERE service_id = @service_id)
        THROW 50015, 'The chosen service does not exist', 1;
    IF EXISTS (SELECT 1 FROM @skills s WHERE NOT EXISTS (SELECT 1 FROM dbo.AISkill a WHERE a.skill_id = s.skill_id))
        THROW 50016, 'One of the chosen skills does not exist', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO dbo.Project (client_id, service_id, title, description, budget, posted_date, deadline, status)
        VALUES (@client_id, @service_id, @title, @description, @budget, @today, @deadline, 'Open');

        SET @project_id = CAST(SCOPE_IDENTITY() AS INT);

        INSERT INTO dbo.ProjectSkill (project_id, skill_id)
        SELECT @project_id, skill_id FROM @skills;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_submit_proposal
    @project_id INT,
    @freelancer_id INT,
    @bid_amount DECIMAL(12,2),
    @estimated_days INT,
    @cover_letter NVARCHAR(4000),
    @proposal_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM dbo.Project WHERE project_id = @project_id)
        THROW 50404, 'Project not found', 1;
    IF @bid_amount IS NULL OR @bid_amount <= 0
        THROW 50020, 'The bid amount must be greater than zero', 1;
    IF @estimated_days IS NULL OR @estimated_days <= 0
        THROW 50021, 'The estimated days must be greater than zero', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO dbo.Proposal (project_id, freelancer_id, bid_amount, estimated_days, cover_letter, status, submitted_at)
        VALUES (@project_id, @freelancer_id, @bid_amount, @estimated_days,
                LTRIM(RTRIM(ISNULL(@cover_letter, ''))), 'Pending', SYSDATETIME());

        SET @proposal_id = CAST(SCOPE_IDENTITY() AS INT);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_accept_proposal
    @proposal_id INT,
    @client_id INT,
    @assignment_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @project_id INT, @bid_amount DECIMAL(12,2), @proposal_status NVARCHAR(20);
    DECLARE @owner_id INT, @project_status NVARCHAR(20);

    SELECT @project_id = project_id, @bid_amount = bid_amount, @proposal_status = status
      FROM dbo.Proposal
     WHERE proposal_id = @proposal_id;

    IF @project_id IS NULL
        THROW 50404, 'Proposal not found', 1;

    SELECT @owner_id = client_id, @project_status = status
      FROM dbo.Project
     WHERE project_id = @project_id;

    IF @client_id IS NULL OR @owner_id <> @client_id
        THROW 50403, 'This project belongs to another client', 1;
    IF @project_status <> 'Open'
        THROW 50030, 'A freelancer can only be selected while the project is open', 1;
    IF @proposal_status <> 'Pending'
        THROW 50031, 'Only a pending proposal can be accepted', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO dbo.Assignment (project_id, proposal_id, agreed_amount, platform_fee, start_date)
        VALUES (@project_id, @proposal_id, @bid_amount, dbo.fn_platform_fee(@bid_amount), CAST(GETDATE() AS DATE));

        SET @assignment_id = CAST(SCOPE_IDENTITY() AS INT);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_withdraw_proposal
    @proposal_id INT,
    @freelancer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @owner_id INT, @status NVARCHAR(20);

    SELECT @owner_id = freelancer_id, @status = status
      FROM dbo.Proposal
     WHERE proposal_id = @proposal_id;

    IF @owner_id IS NULL
        THROW 50404, 'Proposal not found', 1;
    IF @freelancer_id IS NULL OR @owner_id <> @freelancer_id
        THROW 50403, 'This proposal belongs to another freelancer', 1;
    IF @status <> 'Pending'
        THROW 50040, 'Only a pending proposal can be withdrawn', 1;

    UPDATE dbo.Proposal
       SET status = 'Withdrawn'
     WHERE proposal_id = @proposal_id;
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_record_payment
    @assignment_id INT,
    @amount DECIMAL(12,2),
    @method NVARCHAR(20),
    @payment_id INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @project_id INT, @project_status NVARCHAR(20), @outstanding DECIMAL(12,2);

    SELECT @project_id = project_id
      FROM dbo.Assignment
     WHERE assignment_id = @assignment_id;

    IF @project_id IS NULL
        THROW 50404, 'Assignment not found', 1;

    SELECT @project_status = status FROM dbo.Project WHERE project_id = @project_id;

    IF @project_status NOT IN ('In Progress', 'Completed')
        THROW 50050, 'Payments can only be recorded for projects that are in progress or completed', 1;
    IF @method NOT IN ('Card', 'Bank Transfer', 'PayPal')
        THROW 50051, 'The payment method must be one of: Card, Bank Transfer, PayPal', 1;
    IF @amount IS NULL OR @amount <= 0
        THROW 50052, 'The payment amount must be greater than zero', 1;

    SET @outstanding = dbo.fn_project_outstanding(@project_id);
    IF @amount > @outstanding
    BEGIN
        -- THROW needs its message in a variable when it is built from values.
        DECLARE @message NVARCHAR(200) = CONCAT(
            'A payment of ', FORMAT(@amount, '0.00'),
            ' is more than the outstanding amount of ', FORMAT(@outstanding, '0.00'));
        THROW 50053, @message, 1;
    END

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO dbo.Payment (assignment_id, amount, method, status, payment_date)
        VALUES (@assignment_id, @amount, @method, 'Completed', SYSDATETIME());

        SET @payment_id = CAST(SCOPE_IDENTITY() AS INT);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_complete_project
    @project_id INT,
    @actor_role NVARCHAR(20),
    @actor_client_id INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @owner_id INT, @status NVARCHAR(20);
    DECLARE @today DATE = CAST(GETDATE() AS DATE);

    SELECT @owner_id = client_id, @status = status
      FROM dbo.Project
     WHERE project_id = @project_id;

    IF @owner_id IS NULL
        THROW 50404, 'Project not found', 1;
    IF @actor_role IS NULL OR @actor_role NOT IN ('admin', 'client')
        THROW 50403, 'Your account does not have access to this', 1;
    IF @actor_role = 'client' AND (@actor_client_id IS NULL OR @owner_id <> @actor_client_id)
        THROW 50403, 'This project belongs to another client', 1;
    IF @status <> 'In Progress'
        THROW 50060, 'Only a project that is in progress can be completed', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        UPDATE dbo.Project
           SET status = 'Completed', completed_date = @today
         WHERE project_id = @project_id;

        UPDATE dbo.Assignment
           SET end_date = @today
         WHERE project_id = @project_id;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_cancel_project
    @project_id      INT,
    @actor_role      NVARCHAR(20),
    @actor_client_id INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @owner_id INT, @status NVARCHAR(20);

    SELECT @owner_id = client_id, @status = status
      FROM dbo.Project
     WHERE project_id = @project_id;

    IF @owner_id IS NULL
        THROW 50404, 'Project not found', 1;
    IF @actor_role IS NULL OR @actor_role NOT IN ('admin', 'client')
        THROW 50403, 'Your account does not have access to this', 1;
    IF @actor_role = 'client' AND (@actor_client_id IS NULL OR @owner_id <> @actor_client_id)
        THROW 50403, 'This project belongs to another client', 1;
    IF @actor_role = 'admin' AND @status NOT IN ('Open', 'In Progress')
        THROW 50070, 'A completed or cancelled project cannot be cancelled', 1;
    IF @actor_role <> 'admin' AND @status <> 'Open'
        THROW 50071, 'You can only cancel a project while it is open. Ask an administrator for help', 1;

    BEGIN TRY
        BEGIN TRANSACTION;

        UPDATE dbo.Proposal
           SET status = 'Rejected'
         WHERE project_id = @project_id
           AND status = 'Pending';

        UPDATE dbo.Project
           SET status = 'Cancelled'
         WHERE project_id = @project_id;

        UPDATE dbo.Assignment
           SET end_date = CAST(GETDATE() AS DATE)
         WHERE project_id = @project_id
           AND end_date IS NULL;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_find_freelancers_by_skills
    @project_id INT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM dbo.Project WHERE project_id = @project_id)
        THROW 50404, 'Project not found', 1;

    DECLARE @required INT = (SELECT COUNT(*) FROM dbo.ProjectSkill WHERE project_id = @project_id);

    SELECT f.freelancer_id,
           f.full_name,
           f.headline,
           f.hourly_rate,
           COUNT(*) AS matched_skills,
           @required AS required_skills,
           dbo.fn_freelancer_avg_rating(f.freelancer_id) AS avg_rating
      FROM dbo.Freelancer f
      JOIN dbo.UserAccount ua     ON ua.account_id = f.account_id
      JOIN dbo.FreelancerSkill fs ON fs.freelancer_id = f.freelancer_id
      JOIN dbo.ProjectSkill ps    ON ps.skill_id = fs.skill_id
     WHERE ps.project_id = @project_id
       AND ua.is_active = 1
     GROUP BY f.freelancer_id, f.full_name, f.headline, f.hourly_rate
     ORDER BY COUNT(*) DESC,
              dbo.fn_freelancer_avg_rating(f.freelancer_id) DESC,
              f.full_name;
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_revenue_report
    @date_from DATE,
    @date_to DATE
AS
BEGIN
    SET NOCOUNT ON;

    IF @date_from > @date_to
        THROW 50080, 'The start date must not be after the end date', 1;

    DECLARE @end_exclusive DATETIME2(0) = DATEADD(DAY, 1, CAST(@date_to AS DATETIME2(0)));

    SELECT @date_from AS date_from,
           @date_to AS date_to,
           COUNT(*) AS payment_count,
           COALESCE(SUM(amount), 0) AS total_payments,
           dbo.fn_platform_fee(COALESCE(SUM(amount), 0)) AS platform_revenue
      FROM dbo.Payment
     WHERE status = 'Completed'
       AND payment_date >= @date_from
       AND payment_date < @end_exclusive;

    SELECT FORMAT(payment_date, 'yyyy-MM') AS [month],
           SUM(amount) AS total_payments,
           dbo.fn_platform_fee(SUM(amount)) AS platform_revenue
      FROM dbo.Payment
     WHERE status = 'Completed'
       AND payment_date >= @date_from
       AND payment_date < @end_exclusive
     GROUP BY FORMAT(payment_date, 'yyyy-MM')
     ORDER BY FORMAT(payment_date, 'yyyy-MM');
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_freelancer_report
    @freelancer_id INT
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM dbo.Freelancer WHERE freelancer_id = @freelancer_id)
        THROW 50404, 'Freelancer not found', 1;

    -- 1. Profile
    SELECT f.*, ua.email, ua.is_active, ua.created_at
      FROM dbo.Freelancer f
      JOIN dbo.UserAccount ua ON ua.account_id = f.account_id
     WHERE f.freelancer_id = @freelancer_id;

    -- 2. Summary
    SELECT *
      FROM dbo.vw_freelancer_project_summary
     WHERE freelancer_id = @freelancer_id;

    -- 3. Skills
    SELECT s.skill_id, s.skill_name, sc.category_name, fs.proficiency
      FROM dbo.FreelancerSkill fs
      JOIN dbo.AISkill s ON s.skill_id = fs.skill_id
      JOIN dbo.SkillCategory sc ON sc.category_id = s.category_id
     WHERE fs.freelancer_id = @freelancer_id
     ORDER BY sc.category_name, s.skill_name;

    -- 4. Services
    SELECT s.service_id, s.service_name, fs.price
      FROM dbo.FreelancerService fs
      JOIN dbo.AIService s ON s.service_id = fs.service_id
     WHERE fs.freelancer_id = @freelancer_id
     ORDER BY s.service_name;

    -- 5. Assignments
    SELECT v.project_id, v.title, v.project_status, v.client_name,
           v.agreed_amount, v.amount_paid, v.outstanding_amount, v.payment_status
      FROM dbo.vw_project_payment_summary v
     WHERE v.freelancer_id = @freelancer_id
     ORDER BY v.project_id DESC;

    -- 6. Reviews received
    SELECT r.review_id, r.project_id, pr.title, r.rating, r.comment, r.created_at
      FROM dbo.Review r
      JOIN dbo.Project pr ON pr.project_id = r.project_id
      JOIN dbo.Assignment a ON a.project_id = r.project_id
      JOIN dbo.Proposal p ON p.proposal_id = a.proposal_id
     WHERE p.freelancer_id = @freelancer_id
       AND r.direction = 'ClientToFreelancer'
     ORDER BY r.created_at DESC;
END;
GO
