PRAGMA foreign_keys = ON;

CREATE TABLE UserAccount (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT UQ_UserAccount_email  UNIQUE (email),
    CONSTRAINT CK_UserAccount_role   CHECK (role IN ('freelancer', 'client', 'admin', 'manager')),
    CONSTRAINT CK_UserAccount_active CHECK (is_active IN (0, 1))
);

CREATE TABLE Freelancer (
    freelancer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    headline TEXT NOT NULL DEFAULT '',
    bio TEXT NOT NULL DEFAULT '',
    hourly_rate REAL NOT NULL DEFAULT 0,
    country TEXT NOT NULL DEFAULT '',
    experience_years INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT UQ_Freelancer_account UNIQUE (account_id),
    CONSTRAINT FK_Freelancer_account FOREIGN KEY (account_id) REFERENCES UserAccount (account_id),
    CONSTRAINT CK_Freelancer_rate CHECK (hourly_rate >= 0),
    CONSTRAINT CK_Freelancer_experience CHECK (experience_years >= 0)
);

CREATE TABLE Client (
    client_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    contact_name TEXT NOT NULL,
    organisation_name TEXT,
    client_type TEXT NOT NULL DEFAULT 'Individual',
    country TEXT NOT NULL DEFAULT '',
    CONSTRAINT UQ_Client_account UNIQUE (account_id),
    CONSTRAINT FK_Client_account FOREIGN KEY (account_id) REFERENCES UserAccount (account_id),
    CONSTRAINT CK_Client_type CHECK (client_type IN ('Individual', 'Organisation'))
);

CREATE TABLE Staff (
    staff_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    full_name TEXT NOT NULL,
    job_title TEXT NOT NULL DEFAULT '',
    CONSTRAINT UQ_Staff_account UNIQUE (account_id),
    CONSTRAINT FK_Staff_account FOREIGN KEY (account_id) REFERENCES UserAccount (account_id)
);

CREATE TABLE SkillCategory (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    CONSTRAINT UQ_SkillCategory_name UNIQUE (category_name)
);

CREATE TABLE AISkill (
    skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    skill_name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    CONSTRAINT UQ_AISkill_name UNIQUE (skill_name),
    CONSTRAINT FK_AISkill_category FOREIGN KEY (category_id) REFERENCES SkillCategory (category_id)
);

CREATE TABLE AIService (
    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    service_name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    base_price REAL NOT NULL,
    CONSTRAINT UQ_AIService_name UNIQUE (service_name),
    CONSTRAINT FK_AIService_category FOREIGN KEY (category_id) REFERENCES SkillCategory (category_id),
    CONSTRAINT CK_AIService_price CHECK (base_price > 0)
);

-- A freelancer can have many skills (M:N).
CREATE TABLE FreelancerSkill (
    freelancer_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    proficiency TEXT NOT NULL DEFAULT 'Intermediate',
    CONSTRAINT PK_FreelancerSkill PRIMARY KEY (freelancer_id, skill_id),
    CONSTRAINT FK_FreelancerSkill_freelancer FOREIGN KEY (freelancer_id) REFERENCES Freelancer (freelancer_id),
    CONSTRAINT FK_FreelancerSkill_skill FOREIGN KEY (skill_id) REFERENCES AISkill (skill_id),
    CONSTRAINT CK_FreelancerSkill_proficiency CHECK (proficiency IN ('Beginner', 'Intermediate', 'Expert'))
);

-- A freelancer can offer many services, each at their own price (M:N).
CREATE TABLE FreelancerService (
    freelancer_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    price REAL NOT NULL,
    CONSTRAINT PK_FreelancerService PRIMARY KEY (freelancer_id, service_id),
    CONSTRAINT FK_FreelancerService_freelancer FOREIGN KEY (freelancer_id) REFERENCES Freelancer (freelancer_id),
    CONSTRAINT FK_FreelancerService_service FOREIGN KEY (service_id) REFERENCES AIService (service_id),
    CONSTRAINT CK_FreelancerService_price CHECK (price > 0)
);
