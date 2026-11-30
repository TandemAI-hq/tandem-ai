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

CREATE TABLE Project (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    budget REAL NOT NULL,
    posted_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    deadline TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open',
    completed_date TEXT, 
    CONSTRAINT FK_Project_client FOREIGN KEY (client_id) REFERENCES Client (client_id),
    CONSTRAINT FK_Project_service FOREIGN KEY (service_id) REFERENCES AIService (service_id),
    CONSTRAINT CK_Project_budget CHECK (budget > 0),
    CONSTRAINT CK_Project_deadline CHECK (deadline > posted_date),
    CONSTRAINT CK_Project_status CHECK (status IN ('Open', 'In Progress', 'Completed', 'Cancelled'))
);

CREATE TABLE ProjectSkill (
    project_id INTEGER NOT NULL,
    skill_id INTEGER NOT NULL,
    CONSTRAINT PK_ProjectSkill PRIMARY KEY (project_id, skill_id),
    CONSTRAINT FK_ProjectSkill_project FOREIGN KEY (project_id) REFERENCES Project (project_id),
    CONSTRAINT FK_ProjectSkill_skill FOREIGN KEY (skill_id) REFERENCES AISkill (skill_id)
);

CREATE TABLE Proposal (
    proposal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    freelancer_id INTEGER NOT NULL,
    bid_amount REAL NOT NULL,
    estimated_days INTEGER NOT NULL,
    cover_letter TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'Pending',
    submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- A freelancer may bid only once on a project.
    CONSTRAINT UQ_Proposal_project_freelancer UNIQUE (project_id, freelancer_id),
    CONSTRAINT FK_Proposal_project FOREIGN KEY (project_id) REFERENCES Project (project_id),
    CONSTRAINT FK_Proposal_freelancer FOREIGN KEY (freelancer_id) REFERENCES Freelancer (freelancer_id),
    CONSTRAINT CK_Proposal_bid CHECK (bid_amount > 0),
    CONSTRAINT CK_Proposal_days CHECK (estimated_days > 0),
    CONSTRAINT CK_Proposal_status CHECK (status IN ('Pending', 'Accepted', 'Rejected', 'Withdrawn'))
);

CREATE TABLE Assignment (
    assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    proposal_id INTEGER NOT NULL,
    agreed_amount REAL NOT NULL,
    platform_fee REAL NOT NULL,
    amount_paid REAL NOT NULL DEFAULT 0,
    payment_status TEXT NOT NULL DEFAULT 'Unpaid',
    start_date TEXT NOT NULL DEFAULT CURRENT_DATE,
    end_date TEXT,
    CONSTRAINT UQ_Assignment_project UNIQUE (project_id),
    CONSTRAINT UQ_Assignment_proposal UNIQUE (proposal_id),
    CONSTRAINT FK_Assignment_project FOREIGN KEY (project_id) REFERENCES Project (project_id),
    CONSTRAINT FK_Assignment_proposal FOREIGN KEY (proposal_id) REFERENCES Proposal (proposal_id),
    CONSTRAINT CK_Assignment_amount CHECK (agreed_amount > 0),
    CONSTRAINT CK_Assignment_fee CHECK (platform_fee >= 0),
    CONSTRAINT CK_Assignment_paid CHECK (amount_paid >= 0),
    CONSTRAINT CK_Assignment_payment_status CHECK (payment_status IN ('Unpaid', 'Partially Paid', 'Paid'))
);

CREATE TABLE Payment (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    assignment_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    method TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Completed',
    payment_date  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT FK_Payment_assignment FOREIGN KEY (assignment_id) REFERENCES Assignment (assignment_id)
    CONSTRAINT CK_Payment_amount CHECK (amount > 0),
    CONSTRAINT CK_Payment_method CHECK (method IN ('Card', 'Bank Transfer', 'PayPal')),
    CONSTRAINT CK_Payment_status CHECK (status IN ('Completed', 'Pending', 'Failed'))
);

CREATE TABLE Review (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    direction TEXT NOT NULL,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT UQ_Review_project_direction UNIQUE (project_id, direction),
    CONSTRAINT FK_Review_project FOREIGN KEY (project_id) REFERENCES Project (project_id),
    CONSTRAINT CK_Review_direction CHECK (direction IN ('ClientToFreelancer', 'FreelancerToClient')),
    CONSTRAINT CK_Review_rating CHECK (rating BETWEEN 1 AND 5)
);

CREATE TABLE Dispute (
    dispute_id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    raised_by_account_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open',
    resolution_note TEXT,
    resolved_by_staff_id INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    resolved_at TEXT,
    CONSTRAINT FK_Dispute_project FOREIGN KEY (project_id) REFERENCES Project (project_id),
    CONSTRAINT FK_Dispute_account FOREIGN KEY (raised_by_account_id) REFERENCES UserAccount (account_id),
    CONSTRAINT FK_Dispute_staff FOREIGN KEY (resolved_by_staff_id) REFERENCES Staff (staff_id),
    CONSTRAINT CK_Dispute_status CHECK (status IN ('Open', 'Under Review', 'Resolved', 'Rejected'))
);

CREATE INDEX IX_Project_client ON Project (client_id);
CREATE INDEX IX_Project_status ON Project (status);
CREATE INDEX IX_Proposal_freelancer ON Proposal (freelancer_id);
CREATE INDEX IX_Payment_assignment ON Payment (assignment_id);
CREATE INDEX IX_AISkill_category ON AISkill (category_id);
