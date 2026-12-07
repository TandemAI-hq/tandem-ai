CREATE OR ALTER VIEW dbo.vw_freelancer_project_summary AS
SELECT
    f.freelancer_id,
    f.full_name,
    f.country,
    (SELECT COUNT(*)
       FROM dbo.Proposal p
      WHERE p.freelancer_id = f.freelancer_id) AS proposals_sent,
    (SELECT COUNT(*)
       FROM dbo.Assignment a
       JOIN dbo.Proposal p ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id) AS projects_won,
    (SELECT COUNT(*)
       FROM dbo.Assignment a
       JOIN dbo.Proposal p  ON p.proposal_id = a.proposal_id
       JOIN dbo.Project  pr ON pr.project_id = a.project_id
      WHERE p.freelancer_id = f.freelancer_id
        AND pr.status = 'Completed') AS projects_completed,
    (SELECT CAST(ROUND(COALESCE(SUM(a.amount_paid), 0) * (1 - 0.10), 2) AS DECIMAL(12,2))
       FROM dbo.Assignment a
       JOIN dbo.Proposal p ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id) AS total_earned,
    (SELECT CAST(ROUND(COALESCE(AVG(r.rating * 1.0), 0), 2) AS DECIMAL(4,2))
       FROM dbo.Review r
       JOIN dbo.Assignment a ON a.project_id = r.project_id
       JOIN dbo.Proposal p   ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id
        AND r.direction = 'ClientToFreelancer') AS avg_rating
FROM dbo.Freelancer f;
GO

CREATE OR ALTER VIEW dbo.vw_client_project_summary AS
SELECT
    c.client_id,
    COALESCE(c.organisation_name, c.contact_name) AS client_name,
    c.client_type,
    (SELECT COUNT(*) FROM dbo.Project p WHERE p.client_id = c.client_id) AS total_projects,
    (SELECT COUNT(*) FROM dbo.Project p
      WHERE p.client_id = c.client_id AND p.status = 'Open') AS open_projects,
    (SELECT COUNT(*) FROM dbo.Project p
      WHERE p.client_id = c.client_id AND p.status = 'In Progress') AS in_progress_projects,
    (SELECT COUNT(*) FROM dbo.Project p
      WHERE p.client_id = c.client_id AND p.status = 'Completed') AS completed_projects,
    (SELECT COUNT(*) FROM dbo.Project p
      WHERE p.client_id = c.client_id AND p.status = 'Cancelled') AS cancelled_projects,
    (SELECT COALESCE(SUM(a.amount_paid), 0)
       FROM dbo.Assignment a
       JOIN dbo.Project p ON p.project_id = a.project_id
      WHERE p.client_id = c.client_id) AS total_spent
FROM dbo.Client c;
GO

CREATE OR ALTER VIEW dbo.vw_project_payment_summary AS
SELECT
    pr.project_id,
    pr.title,
    pr.status AS project_status,
    c.client_id,
    COALESCE(c.organisation_name, c.contact_name) AS client_name,
    f.freelancer_id,
    f.full_name AS freelancer_name,
    a.assignment_id,
    a.agreed_amount,
    a.platform_fee,
    a.amount_paid,
    a.agreed_amount - a.amount_paid AS outstanding_amount,
    a.payment_status
FROM dbo.Assignment a
JOIN dbo.Project    pr ON pr.project_id = a.project_id
JOIN dbo.Client     c  ON c.client_id = pr.client_id
JOIN dbo.Proposal   p  ON p.proposal_id = a.proposal_id
JOIN dbo.Freelancer f  ON f.freelancer_id = p.freelancer_id;
GO

CREATE OR ALTER VIEW dbo.vw_service_report AS
SELECT
    s.service_id,
    s.service_name,
    sc.category_name,
    s.base_price,
    (SELECT COUNT(*) FROM dbo.Project p WHERE p.service_id = s.service_id) AS project_count,
    (SELECT COUNT(*) FROM dbo.Project p
      WHERE p.service_id = s.service_id AND p.status = 'Completed') AS completed_count,
    (SELECT COALESCE(SUM(p.budget), 0)
       FROM dbo.Project p WHERE p.service_id = s.service_id) AS total_budget,
    (SELECT CAST(ROUND(COALESCE(AVG(p.budget), 0), 2) AS DECIMAL(12,2))
       FROM dbo.Project p WHERE p.service_id = s.service_id) AS average_budget,
    (SELECT COUNT(*) FROM dbo.FreelancerService fs
      WHERE fs.service_id = s.service_id) AS freelancer_count
FROM dbo.AIService s
JOIN dbo.SkillCategory sc ON sc.category_id = s.category_id;
GO

CREATE OR ALTER VIEW dbo.vw_monthly_revenue AS
SELECT
    FORMAT(payment_date, 'yyyy-MM') AS revenue_month,
    COUNT(*) AS payment_count,
    SUM(amount) AS total_payments,
    CAST(ROUND(SUM(amount) * 0.10, 2) AS DECIMAL(12,2)) AS platform_revenue
FROM dbo.Payment
WHERE status = 'Completed'
GROUP BY FORMAT(payment_date, 'yyyy-MM');
GO
