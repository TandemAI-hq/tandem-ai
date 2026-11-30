// Helpers for showing values the same way everywhere.

const moneyFormat = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const numberFormat = new Intl.NumberFormat('en-US');
const dateFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const monthFormat = new Intl.DateTimeFormat('en-GB', { month: 'short', year: 'numeric' });

export function money(value: number | null | undefined): string {
	return moneyFormat.format(value ?? 0);
}

export function number(value: number | null | undefined): string {
	return numberFormat.format(value ?? 0);
}

export function rating(value: number | null | undefined): string {
	return value ? value.toFixed(1) : 'No ratings yet';
}

/** Accepts '2026-09-25' and '2026-09-25 10:10:00'. */
function parse(value: string): Date {
	return new Date(value.replace(' ', 'T'));
}

export function date(value: string | null | undefined): string {
	if (!value) return '';
	const parsed = parse(value);
	return isNaN(parsed.getTime()) ? value : dateFormat.format(parsed);
}

/** ex: '2026-09' -> 'Sep 2026' */
export function month(value: string): string {
	const parsed = parse(value + '-01');
	return isNaN(parsed.getTime()) ? value : monthFormat.format(parsed);
}

export function statValue(value: number, kind: 'number' | 'money' | 'rating'): string {
	if (kind === 'money') return money(value);
	if (kind === 'rating') return value ? value.toFixed(1) + ' / 5' : 'None yet';
	return number(value);
}

export type Tone = 'info' | 'progress' | 'success' | 'danger' | 'neutral';

const tones: Record<string, Tone> = {
	// projects
	Open: 'info',
	'In Progress': 'progress',
	Completed: 'success',
	Cancelled: 'neutral',

	// proposals
	Pending: 'info',
	Accepted: 'success',
	Rejected: 'danger',
	Withdrawn: 'neutral',

	// payment position on an assignment
	Unpaid: 'danger',
	'Partially Paid': 'progress',
	Paid: 'success',

	// individual payments
	Failed: 'danger',

	// disputes
	'Under Review': 'progress',
	Resolved: 'success',

	// accounts
	Active: 'success',
	Deactivated: 'neutral'
};

export function statusTone(status: string): Tone {
	return tones[status] ?? 'neutral';
}

export function initials(name: string): string {
	return name
		.split(/\s+/)
		.slice(0, 2)
		.map((part) => part[0]?.toUpperCase() ?? '')
		.join('');
}
