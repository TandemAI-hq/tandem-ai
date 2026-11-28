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
