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

/** Accepts '2026-09-25' and '2026-09-25 10:10:00'. */
function parse(value: string): Date {
	return new Date(value);
}

export function date(value: string | null | undefined): string {
	if (!value) return '';
	const parsed = parse(value);
	return dateFormat.format(parsed);
}

export function initials(name: string): string {
	return name
		.split(/\s+/)
		.slice(0, 2)
		.map((part) => part[0]?.toUpperCase() ?? '')
		.join('');
}
