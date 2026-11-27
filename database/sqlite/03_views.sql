CREATE VIEW vw_freelancer_project_summary AS
SELECT
    f.freelancer_id,
    f.full_name,
    f.country,
    (SELECT COUNT(*)
       FROM Proposal p
      WHERE p.freelancer_id = f.freelancer_id) AS proposals_sent,
    (SELECT COUNT(*)
       FROM Assignment a
       JOIN Proposal p ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id) AS projects_won,
    (SELECT COUNT(*)
       FROM Assignment a
       JOIN Proposal p  ON p.proposal_id = a.proposal_id
       JOIN Project  pr ON pr.project_id = a.project_id
      WHERE p.freelancer_id = f.freelancer_id
        AND pr.status = 'Completed') AS projects_completed,
    (SELECT ROUND(COALESCE(SUM(a.amount_paid), 0) * (1 - 0.10), 2)
       FROM Assignment a
       JOIN Proposal p ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id) AS total_earned,
    (SELECT ROUND(COALESCE(AVG(r.rating * 1.0), 0), 2)
       FROM Review r
       JOIN Assignment a ON a.project_id = r.project_id
       JOIN Proposal p   ON p.proposal_id = a.proposal_id
      WHERE p.freelancer_id = f.freelancer_id
        AND r.direction = 'ClientToFreelancer') AS avg_rating
FROM Freelancer f;

CREATE VIEW vw_client_project_summary AS
SELECT
    c.client_id,
    COALESCE(c.organisation_name, c.contact_name) AS client_name,
    c.client_type,
    (SELECT COUNT(*) FROM Project p WHERE p.client_id = c.client_id) AS total_projects,
    (SELECT COUNT(*) FROM Project p
      WHERE p.client_id = c.client_id AND p.status = 'Open') AS open_projects,
    (SELECT COUNT(*) FROM Project p
      WHERE p.client_id = c.client_id AND p.status = 'In Progress') AS in_progress_projects,
    (SELECT COUNT(*) FROM Project p
      WHERE p.client_id = c.client_id AND p.status = 'Completed') AS completed_projects,
    (SELECT COUNT(*) FROM Project p
      WHERE p.client_id = c.client_id AND p.status = 'Cancelled') AS cancelled_projects,
    (SELECT ROUND(COALESCE(SUM(a.amount_paid), 0), 2)
       FROM Assignment a
       JOIN Project p ON p.project_id = a.project_id
      WHERE p.client_id = c.client_id) AS total_spent
FROM Client c;

CREATE VIEW vw_project_payment_summary AS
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
    ROUND(a.agreed_amount - a.amount_paid, 2) AS outstanding_amount,
    a.payment_status
FROM Assignment a
JOIN Project pr ON pr.project_id = a.project_id
JOIN Client c ON c.client_id = pr.client_id
JOIN Proposal p ON p.proposal_id = a.proposal_id
JOIN Freelancer f ON f.freelancer_id = p.freelancer_id;

CREATE VIEW vw_service_report AS
SELECT
    s.service_id,
    s.service_name,
    sc.category_name,
    s.base_price,
    (SELECT COUNT(*) FROM Project p WHERE p.service_id = s.service_id) AS project_count,
    (SELECT COUNT(*) FROM Project p
      WHERE p.service_id = s.service_id AND p.status = 'Completed') AS completed_count,
    (SELECT ROUND(COALESCE(SUM(p.budget), 0), 2)
       FROM Project p WHERE p.service_id = s.service_id) AS total_budget,
    (SELECT ROUND(COALESCE(AVG(p.budget), 0), 2)
       FROM Project p WHERE p.service_id = s.service_id) AS average_budget,
    (SELECT COUNT(*) FROM FreelancerService fs
      WHERE fs.service_id = s.service_id) AS freelancer_count
FROM AIService s
JOIN SkillCategory sc ON sc.category_id = s.category_id;

CREATE VIEW vw_monthly_revenue AS
SELECT
    strftime('%Y-%m', payment_date) AS revenue_month,
    COUNT(*) AS payment_count,
    ROUND(SUM(amount), 2) AS total_payments,
    ROUND(SUM(amount) * 0.10, 2) AS platform_revenue
FROM Payment
WHERE status = 'Completed'
GROUP BY strftime('%Y-%m', payment_date);
