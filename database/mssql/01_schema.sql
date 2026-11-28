-- Drop in reverse dependency order (children before parents).
DROP TABLE IF EXISTS dbo.Dispute;
DROP TABLE IF EXISTS dbo.Review;
DROP TABLE IF EXISTS dbo.Payment;
DROP TABLE IF EXISTS dbo.Assignment;
DROP TABLE IF EXISTS dbo.Proposal;
DROP TABLE IF EXISTS dbo.ProjectSkill;
DROP TABLE IF EXISTS dbo.Project;
DROP TABLE IF EXISTS dbo.FreelancerService;
DROP TABLE IF EXISTS dbo.FreelancerSkill;
DROP TABLE IF EXISTS dbo.AIService;
DROP TABLE IF EXISTS dbo.AISkill;
DROP TABLE IF EXISTS dbo.SkillCategory;
DROP TABLE IF EXISTS dbo.Staff;
DROP TABLE IF EXISTS dbo.Client;
DROP TABLE IF EXISTS dbo.Freelancer;
DROP TABLE IF EXISTS dbo.UserAccount;


CREATE TABLE dbo.UserAccount (
    account_id INT IDENTITY(1,1) NOT NULL,
    email NVARCHAR(255) NOT NULL,
    password_hash NVARCHAR(255) NOT NULL,
    role NVARCHAR(20) NOT NULL,
    is_active BIT NOT NULL CONSTRAINT DF_UserAccount_active DEFAULT 1,
    created_at DATETIME2(0)  NOT NULL CONSTRAINT DF_UserAccount_created DEFAULT SYSDATETIME(),
    CONSTRAINT PK_UserAccount PRIMARY KEY (account_id),
    CONSTRAINT UQ_UserAccount_email UNIQUE (email),
    CONSTRAINT CK_UserAccount_role CHECK (role IN ('freelancer', 'client', 'admin', 'manager')),
    CONSTRAINT CK_UserAccount_active CHECK (is_active IN (0, 1))
);

CREATE TABLE dbo.Freelancer (
    freelancer_id INT IDENTITY(1,1) NOT NULL,
    account_id INT NOT NULL,
    full_name NVARCHAR(150) NOT NULL,
    headline NVARCHAR(200) NOT NULL CONSTRAINT DF_Freelancer_headline DEFAULT '',
    bio NVARCHAR(2000) NOT NULL CONSTRAINT DF_Freelancer_bio DEFAULT '',
    hourly_rate DECIMAL(12,2) NOT NULL CONSTRAINT DF_Freelancer_rate DEFAULT 0,
    country NVARCHAR(100) NOT NULL CONSTRAINT DF_Freelancer_country DEFAULT '',
    experience_years INT NOT NULL CONSTRAINT DF_Freelancer_experience DEFAULT 0,
    CONSTRAINT PK_Freelancer PRIMARY KEY (freelancer_id),
    CONSTRAINT UQ_Freelancer_account UNIQUE (account_id),
    CONSTRAINT FK_Freelancer_account FOREIGN KEY (account_id) REFERENCES dbo.UserAccount (account_id),
    CONSTRAINT CK_Freelancer_rate CHECK (hourly_rate >= 0),
    CONSTRAINT CK_Freelancer_experience CHECK (experience_years >= 0)
);

CREATE TABLE dbo.Client (
    client_id INT IDENTITY(1,1) NOT NULL,
    account_id INT NOT NULL,
    contact_name NVARCHAR(150) NOT NULL,
    organisation_name NVARCHAR(200) NULL,
    client_type NVARCHAR(20) NOT NULL CONSTRAINT DF_Client_type DEFAULT 'Individual',
    country NVARCHAR(100) NOT NULL CONSTRAINT DF_Client_country DEFAULT '',
    CONSTRAINT PK_Client PRIMARY KEY (client_id),
    CONSTRAINT UQ_Client_account UNIQUE (account_id),
    CONSTRAINT FK_Client_account FOREIGN KEY (account_id) REFERENCES dbo.UserAccount (account_id),
    CONSTRAINT CK_Client_type CHECK (client_type IN ('Individual', 'Organisation'))
);

 CREATE TABLE dbo.Staff (
    staff_id   INT IDENTITY(1,1) NOT NULL,
    account_id INT NOT NULL,
    full_name  NVARCHAR(150) NOT NULL,
    job_title  NVARCHAR(150) NOT NULL CONSTRAINT DF_Staff_title DEFAULT '',
    CONSTRAINT PK_Staff PRIMARY KEY (staff_id),
    CONSTRAINT UQ_Staff_account UNIQUE (account_id),
    CONSTRAINT FK_Staff_account FOREIGN KEY (account_id) REFERENCES dbo.UserAccount (account_id)
);

CREATE TABLE dbo.SkillCategory (
    category_id INT IDENTITY(1,1) NOT NULL,
    category_name NVARCHAR(100) NOT NULL,
    description NVARCHAR(500) NOT NULL CONSTRAINT DF_SkillCategory_description DEFAULT '',
    CONSTRAINT PK_SkillCategory PRIMARY KEY (category_id),
    CONSTRAINT UQ_SkillCategory_name UNIQUE (category_name)
);

CREATE TABLE dbo.AISkill (
    skill_id INT IDENTITY(1,1) NOT NULL,
    category_id INT NOT NULL,
    skill_name NVARCHAR(100) NOT NULL,
    description NVARCHAR(500) NOT NULL CONSTRAINT DF_AISkill_description DEFAULT '',
    CONSTRAINT PK_AISkill PRIMARY KEY (skill_id),
    CONSTRAINT UQ_AISkill_name UNIQUE (skill_name),
    CONSTRAINT FK_AISkill_category FOREIGN KEY (category_id) REFERENCES dbo.SkillCategory (category_id)
);

CREATE TABLE dbo.AIService (
    service_id INT IDENTITY(1,1) NOT NULL,
    category_id INT NOT NULL,
    service_name NVARCHAR(150) NOT NULL,
    description NVARCHAR(500) NOT NULL CONSTRAINT DF_AIService_description DEFAULT '',
    base_price DECIMAL(12,2) NOT NULL,
    CONSTRAINT PK_AIService PRIMARY KEY (service_id),
    CONSTRAINT UQ_AIService_name UNIQUE (service_name),
    CONSTRAINT FK_AIService_category FOREIGN KEY (category_id) REFERENCES dbo.SkillCategory (category_id),
    CONSTRAINT CK_AIService_price CHECK (base_price > 0)
);

CREATE TABLE dbo.FreelancerSkill (
    freelancer_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency NVARCHAR(20) NOT NULL CONSTRAINT DF_FreelancerSkill_proficiency DEFAULT 'Intermediate',
    CONSTRAINT PK_FreelancerSkill PRIMARY KEY (freelancer_id, skill_id),
    CONSTRAINT FK_FreelancerSkill_freelancer FOREIGN KEY (freelancer_id) REFERENCES dbo.Freelancer (freelancer_id),
    CONSTRAINT FK_FreelancerSkill_skill FOREIGN KEY (skill_id) REFERENCES dbo.AISkill (skill_id),
    CONSTRAINT CK_FreelancerSkill_proficiency CHECK (proficiency IN ('Beginner', 'Intermediate', 'Expert'))
);

CREATE TABLE dbo.FreelancerService (
    freelancer_id INT NOT NULL,
    service_id INT NOT NULL,
    price DECIMAL(12,2) NOT NULL,
    CONSTRAINT PK_FreelancerService PRIMARY KEY (freelancer_id, service_id),
    CONSTRAINT FK_FreelancerService_freelancer FOREIGN KEY (freelancer_id) REFERENCES dbo.Freelancer (freelancer_id),
    CONSTRAINT FK_FreelancerService_service FOREIGN KEY (service_id) REFERENCES dbo.AIService (service_id),
    CONSTRAINT CK_FreelancerService_price CHECK (price > 0)
);

CREATE TABLE dbo.Project (
    project_id INT IDENTITY(1,1) NOT NULL,
    client_id INT NOT NULL,
    service_id INT NOT NULL,
    title NVARCHAR(200) NOT NULL,
    description NVARCHAR(4000) NOT NULL,
    budget DECIMAL(12,2) NOT NULL,
    posted_date DATE NOT NULL CONSTRAINT DF_Project_posted DEFAULT CAST(GETDATE() AS DATE),
    deadline DATE NOT NULL,
    status NVARCHAR(20) NOT NULL CONSTRAINT DF_Project_status DEFAULT 'Open',
    completed_date DATE NULL,                         -- set when the project is completed
    CONSTRAINT PK_Project PRIMARY KEY (project_id),
    CONSTRAINT FK_Project_client FOREIGN KEY (client_id) REFERENCES dbo.Client (client_id),
    CONSTRAINT FK_Project_service FOREIGN KEY (service_id) REFERENCES dbo.AIService (service_id),
    CONSTRAINT CK_Project_budget CHECK (budget > 0),
    CONSTRAINT CK_Project_deadline CHECK (deadline > posted_date),
    CONSTRAINT CK_Project_status CHECK (status IN ('Open', 'In Progress', 'Completed', 'Cancelled'))
);

CREATE TABLE dbo.ProjectSkill (
    project_id INT NOT NULL,
    skill_id INT NOT NULL,
    CONSTRAINT PK_ProjectSkill PRIMARY KEY (project_id, skill_id),
    CONSTRAINT FK_ProjectSkill_project FOREIGN KEY (project_id) REFERENCES dbo.Project (project_id),
    CONSTRAINT FK_ProjectSkill_skill FOREIGN KEY (skill_id) REFERENCES dbo.AISkill (skill_id)
);

CREATE TABLE dbo.Proposal (
    proposal_id INT IDENTITY(1,1) NOT NULL,
    project_id INT NOT NULL,
    freelancer_id INT NOT NULL,
    bid_amount DECIMAL(12,2) NOT NULL,
    estimated_days INT NOT NULL,
    cover_letter NVARCHAR(4000) NOT NULL CONSTRAINT DF_Proposal_cover DEFAULT '',
    status NVARCHAR(20) NOT NULL CONSTRAINT DF_Proposal_status DEFAULT 'Pending',
    submitted_at DATETIME2(0) NOT NULL CONSTRAINT DF_Proposal_submitted DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Proposal PRIMARY KEY (proposal_id),
    CONSTRAINT UQ_Proposal_project_freelancer UNIQUE (project_id, freelancer_id),
    CONSTRAINT FK_Proposal_project FOREIGN KEY (project_id) REFERENCES dbo.Project (project_id),
    CONSTRAINT FK_Proposal_freelancer FOREIGN KEY (freelancer_id) REFERENCES dbo.Freelancer (freelancer_id),
    CONSTRAINT CK_Proposal_bid CHECK (bid_amount > 0),
    CONSTRAINT CK_Proposal_days CHECK (estimated_days > 0),
    CONSTRAINT CK_Proposal_status CHECK (status IN ('Pending', 'Accepted', 'Rejected', 'Withdrawn'))
);

CREATE TABLE dbo.Assignment (
    assignment_id INT IDENTITY(1,1) NOT NULL,
    project_id INT NOT NULL,
    proposal_id INT NOT NULL,
    agreed_amount DECIMAL(12,2) NOT NULL,
    platform_fee DECIMAL(12,2) NOT NULL,
    amount_paid DECIMAL(12,2) NOT NULL CONSTRAINT DF_Assignment_paid DEFAULT 0,
    payment_status NVARCHAR(20) NOT NULL CONSTRAINT DF_Assignment_payment_status DEFAULT 'Unpaid',
    start_date DATE NOT NULL CONSTRAINT DF_Assignment_start DEFAULT CAST(GETDATE() AS DATE),
    end_date DATE NULL,
    CONSTRAINT PK_Assignment PRIMARY KEY (assignment_id),
    -- Only one freelancer can be assigned to a project.
    CONSTRAINT UQ_Assignment_project UNIQUE (project_id),
    CONSTRAINT UQ_Assignment_proposal UNIQUE (proposal_id),
    CONSTRAINT FK_Assignment_project FOREIGN KEY (project_id) REFERENCES dbo.Project (project_id),
    CONSTRAINT FK_Assignment_proposal FOREIGN KEY (proposal_id) REFERENCES dbo.Proposal (proposal_id),
    CONSTRAINT CK_Assignment_amount CHECK (agreed_amount > 0),
    CONSTRAINT CK_Assignment_fee CHECK (platform_fee >= 0),
    CONSTRAINT CK_Assignment_paid CHECK (amount_paid >= 0),
    CONSTRAINT CK_Assignment_payment_status CHECK (payment_status IN ('Unpaid', 'Partially Paid', 'Paid'))
);

CREATE TABLE dbo.Payment (
    payment_id INT IDENTITY(1,1) NOT NULL,
    assignment_id INT NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    method NVARCHAR(20) NOT NULL,
    status NVARCHAR(20) NOT NULL CONSTRAINT DF_Payment_status DEFAULT 'Completed',
    payment_date DATETIME2(0) NOT NULL CONSTRAINT DF_Payment_date DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Payment PRIMARY KEY (payment_id),
    CONSTRAINT FK_Payment_assignment FOREIGN KEY (assignment_id) REFERENCES dbo.Assignment (assignment_id),
    CONSTRAINT CK_Payment_amount CHECK (amount > 0),
    CONSTRAINT CK_Payment_method CHECK (method IN ('Card', 'Bank Transfer', 'PayPal')),
    CONSTRAINT CK_Payment_status CHECK (status IN ('Completed', 'Pending', 'Failed'))
);

CREATE TABLE dbo.Review (
    review_id INT IDENTITY(1,1) NOT NULL,
    project_id INT NOT NULL,
    direction NVARCHAR(20) NOT NULL,
    rating INT NOT NULL,
    comment NVARCHAR(2000) NOT NULL CONSTRAINT DF_Review_comment DEFAULT '',
    created_at DATETIME2(0) NOT NULL CONSTRAINT DF_Review_created DEFAULT SYSDATETIME(),
    CONSTRAINT PK_Review PRIMARY KEY (review_id),
    CONSTRAINT UQ_Review_project_direction UNIQUE (project_id, direction),
    CONSTRAINT FK_Review_project FOREIGN KEY (project_id) REFERENCES dbo.Project (project_id),
    CONSTRAINT CK_Review_direction CHECK (direction IN ('ClientToFreelancer', 'FreelancerToClient')),
    CONSTRAINT CK_Review_rating CHECK (rating BETWEEN 1 AND 5)
);

CREATE TABLE dbo.Dispute (
    dispute_id INT IDENTITY(1,1) NOT NULL,
    project_id INT NOT NULL,
    raised_by_account_id INT NOT NULL,
    subject NVARCHAR(200) NOT NULL,
    description NVARCHAR(4000) NOT NULL,
    status NVARCHAR(20) NOT NULL CONSTRAINT DF_Dispute_status DEFAULT 'Open',
    resolution_note NVARCHAR(2000) NULL,
    resolved_by_staff_id INT NULL,
    created_at DATETIME2(0) NOT NULL CONSTRAINT DF_Dispute_created DEFAULT SYSDATETIME(),
    resolved_at DATETIME2(0) NULL,
    CONSTRAINT PK_Dispute PRIMARY KEY (dispute_id),
    CONSTRAINT FK_Dispute_project FOREIGN KEY (project_id) REFERENCES dbo.Project (project_id),
    CONSTRAINT FK_Dispute_account FOREIGN KEY (raised_by_account_id) REFERENCES dbo.UserAccount (account_id),
    CONSTRAINT FK_Dispute_staff FOREIGN KEY (resolved_by_staff_id) REFERENCES dbo.Staff (staff_id),
    CONSTRAINT CK_Dispute_status CHECK (status IN ('Open', 'Under Review', 'Resolved', 'Rejected'))
);

CREATE INDEX IX_Project_client ON dbo.Project (client_id);
CREATE INDEX IX_Project_status ON dbo.Project (status);
CREATE INDEX IX_Proposal_freelancer ON dbo.Proposal (freelancer_id);
CREATE INDEX IX_Payment_assignment ON dbo.Payment (assignment_id);
CREATE INDEX IX_AISkill_category ON dbo.AISkill (category_id);

