export class ApiError extends Error {
	status: number;

	constructor(status: number, message: string) {
		super(message);
		this.status = status;
	}
}

type Params = Record<string, string | number | boolean | null | undefined>;

let onUnauthorized: () => void = () => {};

export function setUnauthorizedHandler(handler: () => void) {
	onUnauthorized = handler;
}

function buildUrl(path: string, params?: Params): string {
	const query = new URLSearchParams();
	for (const [key, value] of Object.entries(params ?? {})) {

		if (value !== null && value !== undefined && value !== '') query.set(key, String(value));
	}
	const text = query.toString();
	return '/api' + path + (text ? '?' + text : '');
}

async function request<T>(method: string, path: string, body?: unknown, params?: Params): Promise<T> {
	let response: Response;
	try {
		response = await fetch(buildUrl(path, params), {
			method,
			credentials: 'same-origin',
			headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
			body: body === undefined ? undefined : JSON.stringify(body)
		});
	} catch {
		throw new ApiError(0, 'Could not reach the server. Check that the back end is running.');
	}

	const data = await response.json().catch(() => null);

	if (!response.ok) {
		const message = data?.detail ?? `The request failed (${response.status}).`;
		const isAuthCall = path.startsWith('/auth/');
		if (response.status === 401 && !isAuthCall) onUnauthorized();
		throw new ApiError(response.status, message);
	}
	return data as T;
}

export const api = {
	get: <T>(path: string, params?: Params) => request<T>('GET', path, undefined, params),
	post: <T>(path: string, body?: unknown) => request<T>('POST', path, body ?? {}),
	put: <T>(path: string, body?: unknown) => request<T>('PUT', path, body ?? {}),
	del: <T>(path: string) => request<T>('DELETE', path)
};

export function errorMessage(error: unknown): string {
	return error instanceof Error ? error.message : 'Something went wrong.';
}
