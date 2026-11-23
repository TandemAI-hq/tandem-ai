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

-- ---------------------------------------------------------------------
-- Catalogue
-- ---------------------------------------------------------------------
INSERT INTO SkillCategory (category_id, category_name, description) VALUES
(1, 'Machine Learning',            'Classical supervised and unsupervised learning on structured data'),
(2, 'Deep Learning',               'Neural network design, training and deployment'),
(3, 'Natural Language Processing', 'Understanding and generating human language'),
(4, 'Computer Vision',             'Understanding images and video'),
(5, 'Generative AI',               'Large language models and content generation'),
(6, 'Data Analytics',              'Reporting, visualisation and forecasting');

INSERT INTO AISkill (skill_id, category_id, skill_name, description) VALUES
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

INSERT INTO AIService (service_id, category_id, service_name, description, base_price) VALUES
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

INSERT INTO FreelancerSkill (freelancer_id, skill_id, proficiency) VALUES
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

INSERT INTO FreelancerService (freelancer_id, service_id, price) VALUES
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

-- ---------------------------------------------------------------------
-- Projects. All start as Open; later statements move them on.
-- ---------------------------------------------------------------------
INSERT INTO Project (project_id, client_id, service_id, title, description, budget, posted_date, deadline) VALUES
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

INSERT INTO ProjectSkill (project_id, skill_id) VALUES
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
