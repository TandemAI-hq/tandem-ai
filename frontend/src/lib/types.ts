// Shapes of the JSON the API returns; Field names match the database columns

export type Role = 'freelancer' | 'client' | 'admin' | 'manager';

export interface CurrentUser {
	account_id: number;
	email: string;
	role: Role;
	freelancer_id: number | null;
	client_id: number | null;
	staff_id: number | null;
	display_name: string;
}

export interface Stat {
	label: string;
	value: number;
	kind: 'number' | 'money' | 'rating';
}

export interface Category {
	category_id: number;
	category_name: string;
	description: string;
	skill_count: number;
	service_count: number;
}

export interface Skill {
	skill_id: number;
	skill_name: string;
	description: string;
	category_id: number;
	category_name: string;
}

export interface Service {
	service_id: number;
	service_name: string;
	description: string;
	base_price: number;
	category_id: number;
	category_name: string;
}

export interface ProjectSummary {
	project_id: number;
	title: string;
	description: string;
	budget: number;
	posted_date: string;
	deadline: string;
	status: string;
	completed_date: string | null;
	client_id: number;
	client_name: string;
	service_id: number;
	service_name: string;
	category_id: number;
	category_name: string;
	proposal_count: number;
	skills: { skill_id: number; skill_name: string }[];
}

export interface AssignmentSummary {
	assignment_id: number;
	freelancer_id: number;
	freelancer_name: string;
	start_date: string;
	end_date: string | null;
	// The money fields are only sent to the project's client, its assigned
	// freelancer and staff. Everyone else sees who is assigned, nothing more.
	agreed_amount?: number;
	platform_fee?: number;
	amount_paid?: number;
	outstanding_amount?: number;
	payment_status?: string;
}

export interface Review {
	review_id: number;
	direction?: 'ClientToFreelancer' | 'FreelancerToClient';
	rating: number;
	comment: string;
	created_at: string;
	project_id?: number;
	project_title?: string;
	reviewer_name?: string;
}

export interface MyProposal {
	proposal_id: number;
	bid_amount: number;
	estimated_days: number;
	cover_letter: string;
	status: string;
	submitted_at: string;
}

export interface ProjectDetail extends ProjectSummary {
	client: { client_id: number; client_name: string; client_type: string; country: string };
	assignment: AssignmentSummary | null;
	reviews: Review[];
	my_proposal: MyProposal | null;
	viewer: { is_owner: boolean; is_assigned_freelancer: boolean };
}

export interface Proposal extends MyProposal {
	freelancer_id: number;
	freelancer_name: string;
	headline: string;
	avg_rating: number;
	projects_completed: number;
}

export interface Match {
	freelancer_id: number;
	full_name: string;
	headline: string;
	hourly_rate: number;
	matched_skills: number;
	required_skills: number;
	avg_rating: number;
	has_proposed: boolean;
}

export interface FreelancerListItem {
	freelancer_id: number;
	full_name: string;
	headline: string;
	country: string;
	hourly_rate: number;
	experience_years: number;
	avg_rating: number;
	projects_completed: number;
	skills: string[];
}

// A row type for tables that simply display what a view returns.
export type Row = Record<string, any>;

/** one column of a DataTable. */
export interface Column {
	key: string;
	label: string;
	kind?: 'text' | 'money' | 'number' | 'date' | 'month' | 'status' | 'rating';
	/** Makes the cell a link. */
	href?: (row: Row) => string;
	/** A second, smaller line under the value. */
	sub?: (row: Row) => string;
}
