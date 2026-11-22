<script lang="ts">
	import { goto } from '$app/navigation';
	import { errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import Field from '#lib/components/Field.svelte';
	import { session } from '#lib/session.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';

	let role = $state<'freelancer' | 'client'>('client');
	let fullName = $state('');
	let organisationName = $state('');
	let headline = $state('');
	let country = $state('');
	let email = $state('');
	let password = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await session.register({
				role,
				email,
				password,
				full_name: fullName,
				country,
				headline: role === 'freelancer' ? headline : '',
				organisation_name: role === 'client' ? organisationName : null
			});
			toast.success('Account created. Welcome to Tandem AI.');
			await goto(role === 'freelancer' ? '/profile' : '/dashboard');
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<svelte:head>
	<title>Create an account | Tandem AI</title>
</svelte:head>

<div class="auth">
	<div class="panel">
		<h1>Create an account</h1>
		<form class="form" onsubmit={submit}>
			{#if error}<p class="form-error" role="alert">{error}</p>{/if}

			<fieldset>
				<legend class="label">I want to</legend>
				<div class="choices">
					<!-- svelte-ignore a11y_label_has_associated_control (the control is the Material radio inside) -->
					<label class="choice" class:selected={role === 'client'}>
						<md-radio name="role" value="client" checked={role === 'client'} onchange={() => (role = 'client')}></md-radio>
						<span><strong>Hire for AI work</strong><span class="muted small">Post projects and select freelancers</span></span>
					</label>
					<!-- svelte-ignore a11y_label_has_associated_control -->
					<label class="choice" class:selected={role === 'freelancer'}>
						<md-radio name="role" value="freelancer" checked={role === 'freelancer'} onchange={() => (role = 'freelancer')}></md-radio>
						<span><strong>Find AI work</strong><span class="muted small">Send proposals and get paid</span></span>
					</label>
				</div>
			</fieldset>

			<Field label={role === 'client' ? 'Your name (the contact person)' : 'Your name'} bind:value={fullName} required autocomplete="name" />
			{#if role === 'client'}
				<Field label="Organisation name" bind:value={organisationName} hint="Leave empty if you are hiring as an individual." autocomplete="organization" />
			{:else}
				<Field label="Headline" bind:value={headline} placeholder="For example: NLP engineer and chatbot developer" maxlength={200} />
			{/if}
			<Field label="Country" bind:value={country} autocomplete="country-name" />
			<Field label="Email" type="email" bind:value={email} required autocomplete="email" />
			<Field label="Password" type="password" bind:value={password} required autocomplete="new-password" hint="At least 8 characters." />

			<Button variant="primary" type="submit" loading={busy}>Create account</Button>
		</form>
		<p class="small">Already registered? <a href="/login">Log in</a></p>
	</div>
</div>

<style>
	.auth {
		max-width: 32rem;
		margin: var(--space-6) auto;
		padding: 0 var(--space-4);
	}
	.panel {
		display: flex;
		flex-direction: column;
		gap: var(--space-5);
	}
	fieldset {
		border: none;
		margin: 0;
		padding: 0;
	}
	.choices {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(12rem, 1fr));
		gap: var(--space-3);
	}
	.choice {
		display: flex;
		gap: var(--space-3);
		align-items: center;
		border: 1px solid var(--md-sys-color-outline-variant);
		border-radius: var(--shape-md);
		padding: var(--space-3) var(--space-4);
		cursor: pointer;
		margin: 0;
		font-weight: 400;
		font-size: 1rem;
	}
	.choice.selected {
		border-color: transparent;
		background: var(--md-sys-color-secondary-container);
		color: var(--md-sys-color-on-secondary-container);
	}
	.choice.selected .muted {
		color: inherit;
	}
	.choice span {
		display: flex;
		flex-direction: column;
	}
	.choice strong {
		font-weight: 500;
	}
</style>
