-- =====================================================================
-- 06_seed.sql
--
-- Every demo account uses the password:  Password123!
--
-- Run this AFTER 03_triggers.sql. Rows are inserted in the same order the
-- real workflow happens:
--     projects (Open) -> proposals -> assignments -> payments
--     -> completions / cancellations -> reviews -> disputes
-- so the triggers work out project statuses, proposal statuses and
-- payment totals by themselves. Assignment.amount_paid and
-- Assignment.payment_status are never written directly here.
--
-- SET IDENTITY_INSERT ... ON lets us choose the id values ourselves, so
-- the ids match the SQLite version. Only one table may have it ON at a
-- time, which is why each INSERT is wrapped separately.
--
-- Run 01_schema.sql again first if you want to reload this data.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Accounts: 1-10 freelancers, 11-20 clients, 21 admin, 22 manager
-- (The same salt is reused for every demo account. Real registrations
--  made through the app each get their own random salt.)
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.UserAccount ON;
INSERT INTO dbo.UserAccount (account_id, email, password_hash, role, is_active, created_at) VALUES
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
SET IDENTITY_INSERT dbo.UserAccount OFF;
GO

SET IDENTITY_INSERT dbo.Freelancer ON;
INSERT INTO dbo.Freelancer (freelancer_id, account_id, full_name, headline, bio, hourly_rate, country, experience_years) VALUES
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
SET IDENTITY_INSERT dbo.Freelancer OFF;
GO

SET IDENTITY_INSERT dbo.Client ON;
INSERT INTO dbo.Client (client_id, account_id, contact_name, organisation_name, client_type, country) VALUES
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
SET IDENTITY_INSERT dbo.Client OFF;
GO

SET IDENTITY_INSERT dbo.Staff ON;
INSERT INTO dbo.Staff (staff_id, account_id, full_name, job_title) VALUES
(1, 21, 'Dilani Rathnayake', 'Platform Administrator'),
(2, 22, 'Marcus Reid',       'Operations Manager');
SET IDENTITY_INSERT dbo.Staff OFF;
GO

-- ---------------------------------------------------------------------
-- Catalogue
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.SkillCategory ON;
INSERT INTO dbo.SkillCategory (category_id, category_name, description) VALUES
(1, 'Machine Learning',            'Classical supervised and unsupervised learning on structured data'),
(2, 'Deep Learning',               'Neural network design, training and deployment'),
(3, 'Natural Language Processing', 'Understanding and generating human language'),
(4, 'Computer Vision',             'Understanding images and video'),
(5, 'Generative AI',               'Large language models and content generation'),
(6, 'Data Analytics',              'Reporting, visualisation and forecasting');
SET IDENTITY_INSERT dbo.SkillCategory OFF;
GO

SET IDENTITY_INSERT dbo.AISkill ON;
INSERT INTO dbo.AISkill (skill_id, category_id, skill_name, description) VALUES
( 1, 1, 'Scikit-learn',             'Classical ML models in Python'),
( 2, 1, 'XGBoost',                  'Gradient boosted trees'),
( 3, 1, 'Feature Engineering',      'Designing model inputs from raw data'),
( 4, 2, 'PyTorch',                  'Deep learning framework'),
( 5, 2, 'TensorFlow',               'Deep learning framework'),
( 6, 2, 'Model Optimisation',       'Quantisation, pruning and faster inference'),
( 7, 3, 'Text Classification',      'Assigning labels to documents'),
( 8, 3, 'Named Entity Recognition', 'Extracting names, dates and terms from text'),
( 9, 3, 'Sentiment Analysis',       'Detecting opinion in text'),
(10, 4, 'Object Detection',         'Locating objects in images'),
(11, 4, 'Image Segmentation',       'Pixel-level image labelling'),
(12, 4, 'OCR',                      'Reading text from images'),
(13, 5, 'Prompt Engineering',       'Designing and testing LLM prompts'),
(14, 5, 'RAG Pipelines',            'Retrieval-augmented generation'),
(15, 5, 'LLM Fine-tuning',          'Adapting language models to a domain'),
(16, 6, 'SQL Analytics',            'Analytical queries and data modelling'),
(17, 6, 'Data Visualisation',       'Dashboards and charts'),
(18, 6, 'Time Series Forecasting',  'Predicting values over time');
SET IDENTITY_INSERT dbo.AISkill OFF;
GO

SET IDENTITY_INSERT dbo.AIService ON;
INSERT INTO dbo.AIService (service_id, category_id, service_name, description, base_price) VALUES
( 1, 1, 'Predictive Model Development',    'A trained and validated prediction model for tabular data', 1200),
( 2, 1, 'Recommendation System',           'Personalised product or content recommendations',            1800),
( 3, 2, 'Neural Network Training',         'Custom neural network trained on the client''s data',        2000),
( 4, 2, 'Model Deployment and MLOps',      'Packaging, serving and monitoring a model',                  1500),
( 5, 3, 'Chatbot Development',             'A conversational assistant for customers or staff',          1600),
( 6, 3, 'Document Text Mining',            'Extracting structured information from documents',           1100),
( 7, 4, 'Image Recognition System',        'Classifying or detecting objects in images',                 2200),
( 8, 4, 'Video Analytics',                 'Counting, tracking and analysing activity in video',         2800),
( 9, 5, 'LLM Application Development',     'An application built on a large language model',             2500),
(10, 5, 'AI Content Generation Setup',     'Prompted workflows for generating marketing or product text', 900),
(11, 6, 'Dashboard and BI Reporting',      'Interactive dashboards over business data',                   800),
(12, 6, 'Forecasting and Demand Analysis', 'Forecasts for sales, demand or energy',                      1300);
SET IDENTITY_INSERT dbo.AIService OFF;
GO

INSERT INTO dbo.FreelancerSkill (freelancer_id, skill_id, proficiency) VALUES
( 1,  1, 'Expert'),       ( 1,  2, 'Expert'),       ( 1,  3, 'Expert'),       ( 1, 16, 'Intermediate'),
( 2,  7, 'Expert'),       ( 2,  8, 'Expert'),       ( 2,  9, 'Intermediate'), ( 2, 13, 'Intermediate'),
( 3,  4, 'Expert'),       ( 3,  5, 'Intermediate'), ( 3,  6, 'Expert'),       ( 3, 12, 'Intermediate'),
( 4, 10, 'Expert'),       ( 4, 11, 'Expert'),       ( 4,  4, 'Intermediate'),
( 5, 16, 'Expert'),       ( 5, 17, 'Expert'),       ( 5, 18, 'Beginner'),
( 6, 10, 'Expert'),       ( 6, 11, 'Intermediate'), ( 6,  4, 'Expert'),       ( 6,  6, 'Intermediate'),
( 7, 13, 'Expert'),       ( 7, 14, 'Expert'),       ( 7, 15, 'Intermediate'), ( 7,  7, 'Intermediate'),
( 8,  1, 'Expert'),       ( 8,  2, 'Intermediate'), ( 8,  3, 'Expert'),       ( 8,  4, 'Beginner'),
( 9, 18, 'Expert'),       ( 9, 16, 'Intermediate'), ( 9, 17, 'Intermediate'), ( 9,  2, 'Beginner'),
(10, 13, 'Expert'),       (10,  7, 'Intermediate'), (10,  9, 'Intermediate'), (10,  8, 'Beginner');
GO

INSERT INTO dbo.FreelancerService (freelancer_id, service_id, price) VALUES
( 1,  1, 1300), ( 1,  2, 1900),
( 2,  5, 1700), ( 2,  6, 1150),
( 3,  3, 2100), ( 3,  4, 1600),
( 4,  7, 2400), ( 4,  3, 2200),
( 5, 11,  850), ( 5, 12, 1250),
( 6,  7, 2300), ( 6,  8, 3000),
( 7,  9, 2700), ( 7, 10,  950), ( 7,  5, 1800),
( 8,  2, 2000), ( 8,  1, 1400),
( 9, 12, 1350), ( 9, 11,  800),
(10, 10,  900), (10,  6, 1000), (10,  5, 1500);
GO

-- ---------------------------------------------------------------------
-- Projects. All start as Open; later statements move them on.
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Project ON;
INSERT INTO dbo.Project (project_id, client_id, service_id, title, description, budget, posted_date, deadline) VALUES
( 1,  1,  7, 'Chest X-ray abnormality detection',   'Detect and highlight likely abnormalities in chest X-ray images to help radiographers prioritise cases.', 5000, '2026-06-01', '2026-09-30'),
( 2,  2, 12, 'Tea export demand forecasting',       'Forecast monthly export volumes by destination market for the next 12 months.',                        2400, '2026-06-15', '2026-09-15'),
( 3,  3,  1, 'Credit risk scoring model',           'Build an explainable credit scoring model from loan application and repayment history.',               4200, '2026-07-01', '2026-10-31'),
( 4,  5,  2, 'Product recommendation engine',       'Recommend related products on the online store using browsing and purchase history.',                  3800, '2026-07-20', '2026-11-30'),
( 5,  6,  5, 'Student support chatbot',             'A chatbot that answers common questions about courses, fees and deadlines.',                           3000, '2026-08-10', '2026-12-20'),
( 6,  8, 12, 'Solar output forecasting',            'Day-ahead forecasts of solar generation for 14 sites using weather data.',                             2600, '2026-09-01', '2027-01-15'),
( 7,  9,  9, 'Travel itinerary assistant with RAG', 'An assistant that drafts itineraries from our destination guides and partner listings.',               4500, '2026-09-15', '2027-01-31'),
( 8,  3, 11, 'Executive KPI dashboard',             'A dashboard of portfolio KPIs refreshed daily from the data warehouse.',                               1500, '2026-09-20', '2026-12-15'),
( 9,  1,  6, 'Clinical notes entity extraction',    'Extract medications, dosages and diagnoses from anonymised clinical notes.',                           3200, '2026-10-20', '2027-02-28'),
(10,  4, 10, 'Marketing copy generator',            'Prompted workflow that drafts product descriptions and social posts for a small craft shop.',          1200, '2026-10-28', '2027-01-20'),
(11,  7,  7, 'Wildlife camera image classifier',    'Classify species in camera-trap photos and filter out empty frames.',                                  2000, '2026-11-02', '2027-03-01'),
(12, 10,  5, 'Restaurant booking chatbot',          'A chatbot that takes table bookings and answers menu questions.',                                      1800, '2026-08-01', '2026-10-30'),
(13,  2, 11, 'Export sales dashboard',              'Dashboard of export sales by grade, market and month.',                                                1400, '2026-05-10', '2026-07-31'),
(14,  5,  8, 'In-store footfall video analytics',   'Count visitors and measure dwell time from existing in-store cameras.',                                5200, '2026-08-20', '2027-01-10'),
(15,  6,  3, 'Handwriting recognition model',       'Recognise handwritten answers on scanned exam scripts.',                                               3400, '2026-06-20', '2026-10-10');
SET IDENTITY_INSERT dbo.Project OFF;
GO

INSERT INTO dbo.ProjectSkill (project_id, skill_id) VALUES
( 1, 10), ( 1, 11), ( 1,  4),
( 2, 18), ( 2, 16),
( 3,  1), ( 3,  2), ( 3,  3),
( 4,  1), ( 4,  3),
( 5,  7), ( 5, 13),
( 6, 18), ( 6,  2),
( 7, 14), ( 7, 13),
( 8, 16), ( 8, 17),
( 9,  8), ( 9,  7),
(10, 13),
(11, 10), ( 11, 4),
(12,  7), (12, 13),
(13, 17), (13, 16),
(14, 10), (14,  6),
(15,  4), (15, 12);
GO

-- ---------------------------------------------------------------------
-- Proposals. All start as Pending (the project is still Open here).
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Proposal ON;
INSERT INTO dbo.Proposal (proposal_id, project_id, freelancer_id, bid_amount, estimated_days, cover_letter, submitted_at) VALUES
( 1,  1,  6, 4800, 45, 'I have deployed two chest imaging detectors and can share validation results.',      '2026-06-03 10:00:00'),
( 2,  1,  4, 5000, 50, 'Medical imaging is my research area; I would start with a segmentation baseline.',   '2026-06-04 14:20:00'),
( 3,  1,  3, 5200, 40, 'I can train and optimise the network for fast inference on your hardware.',          '2026-06-05 09:10:00'),
( 4,  2,  9, 2300, 30, 'I forecast agricultural exports regularly and will include seasonality by market.',  '2026-06-16 11:30:00'),
( 5,  2,  1, 2400, 35, 'I would combine gradient boosting with calendar features for each market.',          '2026-06-17 16:00:00'),
( 6,  3,  1, 4000, 60, 'I have built scorecards for two lenders, with reason codes for every decision.',     '2026-07-02 09:45:00'),
( 7,  3,  8, 4200, 55, 'Strong feature engineering background; I will document every modelling choice.',     '2026-07-03 13:15:00'),
( 8,  3,  5, 4100, 70, 'I can prepare the data and reporting, working with your modelling team.',            '2026-07-04 10:05:00'),
( 9,  4,  8, 3600, 50, 'Recommenders are my speciality; I will A/B test against your current widget.',       '2026-07-21 12:00:00'),
(10,  4,  1, 3800, 45, 'I would start with a simple co-purchase model and improve from there.',              '2026-07-22 15:40:00'),
(11,  5,  2, 2900, 40, 'I build support chatbots and can cover English, Sinhala and Tamil questions.',       '2026-08-11 09:30:00'),
(12,  5,  7, 3000, 35, 'I would ground the bot on your handbook using retrieval so answers stay accurate.',  '2026-08-12 11:10:00'),
(13,  5, 10, 2800, 45, 'I can design the prompts and the fallback flow for unanswered questions.',           '2026-08-13 17:25:00'),
(14,  6,  9, 2500, 40, 'Energy forecasting is my main work; I will provide prediction intervals too.',       '2026-09-02 08:50:00'),
(15,  6,  5, 2600, 30, 'I can deliver the forecasts with a monitoring dashboard.',                           '2026-09-03 14:00:00'),
(16,  7,  7, 4400, 60, 'I have shipped three retrieval-based assistants and will include an evaluation set.', '2026-09-16 10:20:00'),
(17,  7,  2, 4500, 55, 'I can build the conversation flow and entity handling for dates and places.',        '2026-09-17 12:45:00'),
(18,  7, 10, 4300, 65, 'Prompt design and testing for itinerary quality is where I can help most.',          '2026-09-18 09:00:00'),
(19,  8,  5, 1450, 20, 'I build KPI dashboards weekly; I will start from your existing warehouse views.',    '2026-09-21 11:00:00'),
(20,  8,  9, 1500, 25, 'I can add trend forecasts to the KPI tiles.',                                        '2026-09-22 15:30:00'),
(21,  9,  2, 3100, 45, 'Clinical entity extraction is close to my previous pharmacy notes project.',         '2026-10-21 10:10:00'),
(22,  9, 10, 3000, 50, 'I would combine a labelled sample with an LLM-assisted annotation pass.',            '2026-10-22 13:00:00'),
(23,  9,  7, 3200, 40, 'I can use an LLM extraction pipeline with strict output validation.',                '2026-10-23 16:40:00'),
(24, 10,  7, 1100, 15, 'I will set up reusable prompts and a simple review step for brand voice.',           '2026-10-29 09:20:00'),
(25, 10, 10, 1200, 14, 'Content generation workflows are my core service; I can start this week.',          '2026-10-30 11:55:00'),
(26, 11,  6, 1900, 30, 'I have worked with camera-trap data and can handle empty-frame filtering.',          '2026-11-03 10:00:00'),
(27, 11,  4, 2000, 28, 'I would fine-tune a detector and report accuracy per species.',                      '2026-11-04 14:15:00'),
(28, 11,  3, 1950, 35, 'I can train a compact model that runs on a laptop.',                                 '2026-11-05 09:35:00'),
(29, 12,  2, 1700, 30, 'I have built booking assistants for two restaurants.',                               '2026-08-02 10:30:00'),
(30, 12,  7, 1800, 25, 'I can connect the bot to your booking sheet.',                                       '2026-08-03 12:10:00'),
(31, 13,  5, 1350, 20, 'I can deliver the sales dashboard with drill-down by grade and market.',             '2026-05-11 09:00:00'),
(32, 13,  9, 1400, 18, 'I would add a simple forecast line to each chart.',                                  '2026-05-12 15:20:00'),
(33, 14,  6, 5000, 70, 'I have delivered footfall counting for two retail chains.',                          '2026-08-21 11:40:00'),
(34, 14,  4, 5200, 75, 'I can build the detection and tracking pipeline and validate against manual counts.', '2026-08-22 13:30:00'),
(35, 15,  3, 3300, 55, 'Handwriting recognition is a strong fit; I will tune for your exam script layout.',  '2026-06-21 10:15:00'),
(36, 15,  4, 3400, 60, 'I can segment answer regions before recognition to improve accuracy.',               '2026-06-22 16:05:00');
SET IDENTITY_INSERT dbo.Proposal OFF;
GO

-- Two freelancers withdrew their proposals before a decision was made.
UPDATE Proposal SET status = 'Withdrawn' WHERE proposal_id IN (18, 28);
GO

-- ---------------------------------------------------------------------
-- Assignments. trg_assignment_after_insert now sets each project to
-- In Progress, the chosen proposal to Accepted and the rest to Rejected.
-- platform_fee is 10% of the agreed amount.
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Assignment ON;
INSERT INTO dbo.Assignment (assignment_id, project_id, proposal_id, agreed_amount, platform_fee, start_date) VALUES
( 1,  1,  1, 4800, 480, '2026-06-10'),
( 2,  2,  4, 2300, 230, '2026-06-22'),
( 3,  3,  6, 4000, 400, '2026-07-08'),
( 4,  4,  9, 3600, 360, '2026-07-28'),
( 5,  5, 11, 2900, 290, '2026-08-18'),
( 6,  6, 14, 2500, 250, '2026-09-10'),
( 7,  7, 16, 4400, 440, '2026-09-24'),
( 8,  8, 19, 1450, 145, '2026-09-27'),
( 9, 13, 31, 1350, 135, '2026-05-16'),
(10, 14, 33, 5000, 500, '2026-08-28'),
(11, 15, 35, 3300, 330, '2026-06-28');
SET IDENTITY_INSERT dbo.Assignment OFF;
GO

-- ---------------------------------------------------------------------
-- Payments. trg_payment_after_insert recalculates amount_paid and
-- payment_status on the assignment after each row.
-- Only 'Completed' payments count; one is Failed and one is Pending.
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Payment ON;
INSERT INTO dbo.Payment (payment_id, assignment_id, amount, method, status, payment_date) VALUES
( 1,  9,  675, 'Card',          'Completed', '2026-06-05 10:00:00'),
( 2,  1, 2400, 'Bank Transfer', 'Completed', '2026-07-15 09:30:00'),
( 3,  2, 1150, 'Card',          'Completed', '2026-07-20 14:10:00'),
( 4,  9,  675, 'Card',          'Completed', '2026-07-25 11:20:00'),
( 5, 11, 1650, 'PayPal',        'Completed', '2026-08-01 16:00:00'),
( 6,  3, 2000, 'Bank Transfer', 'Completed', '2026-08-15 10:45:00'),
( 7,  4, 1800, 'Card',          'Completed', '2026-09-05 13:00:00'),
( 8,  2, 1150, 'Card',          'Completed', '2026-09-10 09:15:00'),
( 9,  5, 1000, 'PayPal',        'Completed', '2026-09-15 15:30:00'),
(10, 10, 1500, 'Bank Transfer', 'Completed', '2026-09-20 12:00:00'),
(11,  1, 2400, 'Bank Transfer', 'Completed', '2026-09-25 10:10:00'),
(12,  3, 1000, 'Bank Transfer', 'Completed', '2026-10-01 11:00:00'),
(13, 11, 1650, 'PayPal',        'Completed', '2026-10-05 14:40:00'),
(14,  7, 1500, 'Card',          'Completed', '2026-10-10 09:50:00'),
(15,  3, 1000, 'Card',          'Failed',    '2026-10-20 16:20:00'),
(16,  5,  500, 'PayPal',        'Completed', '2026-10-20 17:05:00'),
(17,  3, 1000, 'PayPal',        'Completed', '2026-10-28 10:30:00'),
(18,  8, 1450, 'Bank Transfer', 'Completed', '2026-10-30 13:15:00'),
(19,  4, 1200, 'Card',          'Completed', '2026-11-05 11:45:00'),
(20,  6, 1250, 'Bank Transfer', 'Pending',   '2026-11-10 09:00:00');
SET IDENTITY_INSERT dbo.Payment OFF;
GO

-- ---------------------------------------------------------------------
-- Completed projects.
-- ---------------------------------------------------------------------
UPDATE Project SET status = 'Completed', completed_date = '2026-07-25' WHERE project_id = 13;
UPDATE Project SET status = 'Completed', completed_date = '2026-09-10' WHERE project_id = 2;
UPDATE Project SET status = 'Completed', completed_date = '2026-09-25' WHERE project_id = 1;
UPDATE Project SET status = 'Completed', completed_date = '2026-10-05' WHERE project_id = 15;
UPDATE Project SET status = 'Completed', completed_date = '2026-10-28' WHERE project_id = 3;
UPDATE Project SET status = 'Completed', completed_date = '2026-11-05' WHERE project_id = 4;
GO

UPDATE Assignment SET end_date = '2026-07-25' WHERE project_id = 13;
UPDATE Assignment SET end_date = '2026-09-10' WHERE project_id = 2;
UPDATE Assignment SET end_date = '2026-09-25' WHERE project_id = 1;
UPDATE Assignment SET end_date = '2026-10-05' WHERE project_id = 15;
UPDATE Assignment SET end_date = '2026-10-28' WHERE project_id = 3;
UPDATE Assignment SET end_date = '2026-11-05' WHERE project_id = 4;
GO

-- ---------------------------------------------------------------------
-- Cancelled projects.
--   12: cancelled by the client while still Open; pending proposals rejected.
--   14: cancelled by an administrator while In Progress, after a dispute.
-- ---------------------------------------------------------------------
UPDATE Proposal SET status = 'Rejected' WHERE project_id = 12 AND status = 'Pending';
UPDATE Project  SET status = 'Cancelled' WHERE project_id = 12;
GO

UPDATE Project    SET status = 'Cancelled' WHERE project_id = 14;
UPDATE Assignment SET end_date = '2026-10-15' WHERE project_id = 14;
GO

-- ---------------------------------------------------------------------
-- Reviews (only allowed on Completed projects by trg_review_check_project_completed).
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Review ON;
INSERT INTO dbo.Review (review_id, project_id, direction, rating, comment, created_at) VALUES
( 1, 13, 'ClientToFreelancer', 5, 'Clear dashboard, delivered early and easy to hand over to our sales team.',  '2026-07-27 10:00:00'),
( 2, 13, 'FreelancerToClient', 5, 'Well-prepared data and quick answers to every question.',                    '2026-07-28 09:30:00'),
( 3,  2, 'ClientToFreelancer', 4, 'Forecasts were accurate for most markets; one market needed a second pass.', '2026-09-12 14:00:00'),
( 4,  2, 'FreelancerToClient', 5, 'Great collaboration and prompt payment.',                                    '2026-09-13 11:15:00'),
( 5,  1, 'ClientToFreelancer', 5, 'Excellent detector and very thorough validation report.',                    '2026-09-27 09:45:00'),
( 6,  1, 'FreelancerToClient', 4, 'Good brief; access to the image archive took a while to arrange.',           '2026-09-28 16:20:00'),
( 7, 15, 'ClientToFreelancer', 4, 'Recognition accuracy met the target. Documentation could be fuller.',        '2026-10-07 10:30:00'),
( 8, 15, 'FreelancerToClient', 3, 'Feedback on deliverables was slow, which delayed the final milestone.',      '2026-10-08 13:00:00'),
( 9,  3, 'ClientToFreelancer', 5, 'The reason codes made the model easy to explain to our risk committee.',     '2026-10-30 15:10:00'),
(10,  3, 'FreelancerToClient', 4, 'Professional team. One card payment failed but was sorted out quickly.',     '2026-10-31 09:00:00'),
(11,  4, 'ClientToFreelancer', 5, 'Click-through on recommendations is up noticeably since launch.',            '2026-11-07 11:40:00');
SET IDENTITY_INSERT dbo.Review OFF;
GO

-- ---------------------------------------------------------------------
-- Disputes.
-- ---------------------------------------------------------------------
SET IDENTITY_INSERT dbo.Dispute ON;
INSERT INTO dbo.Dispute (dispute_id, project_id, raised_by_account_id, subject, description, status, resolution_note, resolved_by_staff_id, created_at, resolved_at) VALUES
( 1, 14, 15, 'Missed milestones',                    'Two agreed milestones passed with no working demo.',                               'Resolved',     'Both sides agreed to stop. Project cancelled by an administrator; the first instalment stands.', 1, '2026-10-08 10:00:00', '2026-10-15 15:00:00'),
( 2, 14,  6, 'Scope changed after agreement',        'Three extra camera sites were added without a change to the budget.',              'Rejected',     'The extra sites were listed in the original project description.',                             1, '2026-10-09 11:30:00', '2026-10-15 15:10:00'),
( 3,  4,  8, 'Final instalment outstanding',         'The project is complete but the last 600.00 has not been paid.',                   'Open',         NULL,                                                                                         NULL, '2026-11-09 09:20:00', NULL),
( 4,  5, 16, 'Chatbot answers off-topic',            'The bot sometimes answers questions about other institutions.',                    'Under Review', NULL,                                                                                         NULL, '2026-11-01 14:00:00', NULL),
( 5,  3, 13, 'Failed card payment shown on account', 'A failed payment of 1000.00 appears in our history; please confirm it was not charged.', 'Resolved', 'Confirmed the failed payment was not charged and does not count towards the total.',      1, '2026-10-21 10:15:00', '2026-10-22 09:00:00'),
( 6,  7,  7, 'Access to documents delayed',          'Destination guides were shared three weeks later than agreed.',                    'Open',         NULL,                                                                                         NULL, '2026-11-06 12:40:00', NULL),
( 7,  1, 11, 'Model documentation incomplete',       'The handover did not include retraining instructions.',                            'Resolved',     'Freelancer supplied the retraining guide; client confirmed.',                                  1, '2026-09-29 10:00:00', '2026-10-03 16:30:00'),
( 8,  6,  9, 'No payment after first delivery',      'First forecasts were delivered in October and no payment has completed yet.',      'Under Review', NULL,                                                                                         NULL, '2026-11-11 08:45:00', NULL),
( 9,  2, 12, 'Forecast accuracy below target',       'One market missed the agreed accuracy target in the first version.',               'Rejected',     'The revised forecast met the target before completion.',                                       1, '2026-09-05 13:20:00', '2026-09-09 10:00:00'),
(10, 15,  3, 'Late review of deliverables',          'Deliverables waited two weeks for client feedback.',                               'Resolved',     'Client acknowledged the delay; deadline was extended by mutual agreement.',                    1, '2026-09-20 09:10:00', '2026-09-24 14:00:00');
SET IDENTITY_INSERT dbo.Dispute OFF;
GO
