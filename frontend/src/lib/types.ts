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
