import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
	plugins: [
		sveltekit({
			compilerOptions: {
				// Force runes mode for the project, except for libraries. Can be removed in svelte 6.
				runes: ({ filename }) =>
					filename.split(/[/\\]/).includes('node_modules') ? undefined : true
			},

			// The app runs entirely in the browser and talks to the Litestar API,
			// so it is built as a single-page app: every URL falls back to 200.html.
			adapter: adapter({ fallback: '200.html' })
		})
	],
	server: {
		// During development, forward /api calls to the Litestar back end.
		proxy: {
			'/api': 'http://127.0.0.1:8000'
		}
	}
});
