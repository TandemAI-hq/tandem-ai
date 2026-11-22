-- scratch queries while working out the report numbers (not run by the app)

-- projects and money per client
SELECT c.client_id, c.contact_name, COUNT(p.project_id) AS projects
  FROM Client c
  LEFT JOIN Project p ON p.client_id = c.client_id
 GROUP BY c.client_id, c.contact_name;

-- what each freelancer earned so far
SELECT f.freelancer_id, f.full_name, SUM(a.amount_paid) AS paid
  FROM Freelancer f
  JOIN Proposal pr  ON pr.freelancer_id = f.freelancer_id
  JOIN Assignment a ON a.proposal_id = pr.proposal_id
 GROUP BY f.freelancer_id, f.full_name;
