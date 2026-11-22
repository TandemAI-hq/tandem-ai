-- ====================================================================
-- 04_seed.sql
--
-- Sample data. Every demo account uses the password:  Password123!
--
-- IMPORTANT: this file runs AFTER the triggers are created, and inserts
-- rows in the same order the real workflow happens:
--     projects (Open) -> proposals -> assignments -> payments
--     -> completions / cancellations -> reviews -> disputes
-- So the triggers work out project statuses, proposal statuses and
-- payment tota=ls by themselves. Assignment.amount_paid and
-- Assignment.payment_status are never written directly here.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Accounts: 1-10 freelancers, 11-20 clients, 21 admin, 22 manager
-- (The same salt is reused for every demo account. Real registrations
--  made through the app each get their own random salt.)
-- ---------------------------------------------------------------------
INSERT INTO UserAccount (account_id, email, password_hash, role, is_active, created_at) VALUES
( 1, 'freelancer1@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-02 09:15:00'),
( 2, 'freelancer2@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-05 11:40:00'),
( 3, 'freelancer3@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-09 14:05:00'),
( 4, 'freelancer4@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-14 08:30:00'),
( 5, 'freelancer5@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-20 16:20:00'),
( 6, 'freelancer6@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-04-27 10:00:00'),
( 7, 'freelancer7@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-05-03 13:45:00'),
( 8, 'freelancer8@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-05-11 09:50:00'),
( 9, 'freelancer9@aifreelance.test',  'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-05-18 15:10:00'),
(10, 'freelancer10@aifreelance.test', 'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'freelancer', 1, '2026-05-26 12:25:00'),
(11, 'client1@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-04-03 10:10:00'),
(12, 'client2@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-04-08 09:00:00'),
(13, 'client3@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-04-16 14:30:00'),
(14, 'client4@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-05-02 11:15:00'),
(15, 'client5@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-05-09 16:45:00'),
(16, 'client6@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-05-21 08:20:00'),
(17, 'client7@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-06-04 13:00:00'),
(18, 'client8@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-06-18 10:35:00'),
(19, 'client9@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-07-01 15:55:00'),
(20, 'client10@aifreelance.test',     'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'client',     1, '2026-07-12 09:05:00'),
(21, 'admin@aifreelance.test',        'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'admin',      1, '2026-03-20 08:00:00'),
(22, 'manager@aifreelance.test',      'scrypt$a3f1c9e27b5d48069c1e2f3a4b5c6d7e$0b7cd007287446c0249a3a7edfcc7812f5fac5d2a9feb9f9817cea02a4c78145', 'manager',    1, '2026-03-20 08:05:00');

INSERT INTO Freelancer (freelancer_id, account_id, full_name, headline, bio, hourly_rate, country, experience_years) VALUES
( 1,  1, 'Nimal Perera',       'Machine learning engineer for finance and retail', 'Builds credit scoring, churn and demand models with a focus on explainability.', 45, 'Sri Lanka',      6),
( 2,  2, 'Ayesha Fernando',    'NLP specialist and chatbot developer',             'Designs conversational assistants and text pipelines in English, Sinhala and Tamil.', 40, 'Sri Lanka', 5),
( 3,  3, 'Kasun Jayawardena',  'Deep learning engineer',                           'Trains and optimises neural networks for vision and handwriting recognition.', 50, 'Sri Lanka',       7),
( 4,  4, 'Priya Nair',         'Computer vision researcher',                       'Works on medical imaging, segmentation and detection models.', 55, 'India',                         8),
( 5,  5, 'Daniel Okafor',      'Data analyst and BI developer',                    'Turns messy operational data into dashboards that managers actually use.', 35, 'Nigeria',          4),
( 6,  6, 'Mei Tanaka',         'Computer vision engineer',                         'Ships object detection and video analytics systems to production.', 60, 'Japan',                    9),
( 7,  7, 'Lucas Almeida',      'Generative AI application developer',              'Builds LLM applications with retrieval, evaluation and guardrails.', 65, 'Brazil',                  5),
( 8,  8, 'Sara Lindqvist',     'Recommender systems engineer',                     'Personalisation and ranking models for e-commerce and media.', 58, 'Sweden',                        7),
( 9,  9, 'Tharindu Silva',     'Forecasting and time series analyst',              'Demand, energy and sales forecasting with classical and ML methods.', 38, 'Sri Lanka',             5),
(10, 10, 'Hannah Becker',      'Prompt engineer and NLP developer',                'Content generation workflows, prompt design and text classification.', 42, 'Germany',              3);

INSERT INTO Client (client_id, account_id, contact_name, organisation_name, client_type, country) VALUES
( 1, 11, 'Ruwan Dissanayake',  'MediScan Lanka',       'Organisation', 'Sri Lanka'),
( 2, 12, 'Shanika Abeysekera', 'Ceylon Tea Exports',   'Organisation', 'Sri Lanka'),
( 3, 13, 'Oliver Grant',       'FinEdge Analytics',    'Organisation', 'United Kingdom'),
( 4, 14, 'Amara Wijesinghe',   NULL,                   'Individual',   'Sri Lanka'),
( 5, 15, 'Chloe Martin',       'UrbanRetail Co',       'Organisation', 'Australia'),
( 6, 16, 'Farah Hassan',       'EduSpark',             'Organisation', 'United Arab Emirates'),
( 7, 17, 'Tom Hughes',         NULL,                   'Individual',   'United Kingdom'),
( 8, 18, 'Ingrid Solberg',     'GreenGrid Energy',     'Organisation', 'Norway'),
( 9, 19, 'Rafael Costa',       'TravelLoop',           'Organisation', 'Portugal'),
(10, 20, 'Ishara Gunawardena', NULL,                   'Individual',   'Sri Lanka');

INSERT INTO Staff (staff_id, account_id, full_name, job_title) VALUES
(1, 21, 'Dilani Rathnayake', 'Platform Administrator'),
(2, 22, 'Marcus Reid',       'Operations Manager');
