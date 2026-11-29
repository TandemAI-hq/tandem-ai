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
