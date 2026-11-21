# Database notes

Naming: tables PascalCase, columns snake_case, constraints PK_/FK_/UQ_/CK_ + table.

Order to create tables (because of foreign keys):
1. UserAccount, then Freelancer / Client / Staff
2. SkillCategory, AISkill, AIService
3. FreelancerSkill, FreelancerService
4. Project, ProjectSkill, Proposal, Assignment
5. Payment, Review, Dispute

Dates are TEXT in sqlite (YYYY-MM-DD). Booleans are 0/1.
