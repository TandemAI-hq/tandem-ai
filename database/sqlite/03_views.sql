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
