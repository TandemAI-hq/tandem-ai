<script lang="ts">
	import { goto } from '$app/navigation';
	import { errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import Field from '#lib/components/Field.svelte';
	import { session } from '#lib/session.svelte.ts';

	let email = $state('');
	let password = $state('');
	let error = $state('');
	let busy = $state(false);

	// The demo accounts created by the sample data. They all share one password.
	const demoPassword = 'Password123!';
	const demoAccounts = [
		{ label: 'Freelancer', name: 'Nimal Perera', email: 'freelancer1@aifreelance.test' },
		{ label: 'Client', name: 'MediScan Lanka', email: 'client1@aifreelance.test' },
		{ label: 'Administrator', name: 'Dilani Rathnayake', email: 'admin@aifreelance.test' },
		{ label: 'Manager', name: 'Marcus Reid', email: 'manager@aifreelance.test' }
	];

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await session.login(email, password);
			await goto('/dashboard');
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}

	function useDemo(account: { email: string }) {
		email = account.email;
		password = demoPassword;
		error = '';
	}
</script>

<svelte:head>
	<title>Log in | Tandem AI</title>
</svelte:head>

<div class="auth">
	<div class="panel">
		<h1>Log in</h1>
		<form class="form" onsubmit={submit}>
			{#if error}<p class="form-error" role="alert">{error}</p>{/if}
			<Field label="Email" type="email" bind:value={email} required autocomplete="email" />
			<Field label="Password" type="password" bind:value={password} required autocomplete="current-password" />
			<Button variant="primary" type="submit" loading={busy}>Log in</Button>
		</form>
		<p class="small">New here? <a href="/register">Create an account</a></p>
	</div>

	<aside>
		<h2>Demo accounts</h2>
		<p class="muted small">Choose one to fill in the form, then log in. Freelancers 1 to 10 and clients 1 to 10 all exist.</p>
		<ul class="demo">
			{#each demoAccounts as account}
				<li>
					<button type="button" onclick={() => useDemo(account)}>
						<span class="demo-role">{account.label}</span>
						<span class="muted small">{account.name}</span>
						<span class="small">{account.email}</span>
					</button>
				</li>
			{/each}
		</ul>
		<p class="muted small">Password for every demo account: <strong>{demoPassword}</strong></p>
	</aside>
</div>

<style>
	.auth {
		max-width: 56rem;
		margin: var(--space-6) auto;
		padding: 0 var(--space-4);
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
		gap: var(--space-6);
		align-items: start;
	}
	.panel {
		display: flex;
		flex-direction: column;
		gap: var(--space-5);
	}
	aside {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
		padding-top: var(--space-2);
	}
	.demo {
		list-style: none;
		margin: 0;
		padding: 0;
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
	}
	.demo button {
		width: 100%;
		text-align: left;
		font: inherit;
		background: var(--md-sys-color-surface);
		border: 1px solid var(--md-sys-color-outline-variant);
		border-radius: var(--shape-sm);
		padding: var(--space-3) var(--space-4);
		cursor: pointer;
		display: grid;
		grid-template-columns: 1fr auto;
		gap: 0 var(--space-3);
		color: var(--md-sys-color-on-surface);
	}
	.demo button:hover {
		border-color: var(--md-sys-color-primary);
	}
	.demo-role {
		font-weight: 500;
	}
	.demo button .small:last-child {
		grid-column: 1 / -1;
		color: var(--md-sys-color-on-surface-variant);
	}
</style>
