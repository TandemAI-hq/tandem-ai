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
