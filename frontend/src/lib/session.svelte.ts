// Who is logged in. Shared by every page.

import { goto } from '$app/navigation';
import { api, setUnauthorizedHandler } from '#lib/api.ts';
import type { CurrentUser, Role } from '#lib/types.ts';

class Session {
	user = $state<CurrentUser | null>(null);
	// False until the first "who am I" check has finished.
	loaded = $state(false);

	// Ask who we are. Called once when the app starts.
	async load() {
		try {
			this.user = await api.get<CurrentUser>('/auth/me');
		} catch {
			this.user = null;
		}
		this.loaded = true;
	}

	async login(email: string, password: string) {
		this.user = await api.post<CurrentUser>('/auth/login', { email, password });
	}

	async register(details: Record<string, unknown>) {
		this.user = await api.post<CurrentUser>('/auth/register', details);
	}

	async logout() {
		await api.post('/auth/logout').catch(() => {});
		this.user = null;
		await goto('/login');
	}

	// Re-read the user, for example after the display name changes.
	async refresh() {
		await this.load();
	}

	is(...roles: Role[]): boolean {
		return this.user !== null && roles.includes(this.user.role);
	}
}

export const session = new Session();

// If any API call answers 401 the session has expired or the account was
// deactivated: forget the user and go to the login page.
setUnauthorizedHandler(() => {
	session.user = null;
	goto('/login');
});

// Which roles may open which parts of the app. Pages not listed here are
// open to every logged-in user. The API enforces the same rules; this only
// keeps people away from pages that would show them errors.
const restricted: [prefix: string, roles: Role[]][] = [
	['/admin', ['admin']],
	['/reports', ['admin', 'manager']],
	['/projects/new', ['client']],
	['/my-projects', ['client']],
	['/proposals', ['freelancer']],
	['/assignments', ['freelancer']],
	['/payments', ['freelancer', 'client']],
	['/disputes', ['freelancer', 'client']],
	['/profile', ['freelancer', 'client']]
];

export const publicPaths = ['/', '/login', '/register'];

export function mayOpen(path: string, role: Role): boolean {
	const rule = restricted.find(([prefix]) => path === prefix || path.startsWith(prefix + '/'));
	return rule ? rule[1].includes(role) : true;
}
