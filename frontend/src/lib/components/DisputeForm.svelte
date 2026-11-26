<script lang="ts">
	// Raise a complaint about a project for an administrator to look at.
	import { api, errorMessage } from '#lib/api.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import Button from './Button.svelte';
	import Field from './Field.svelte';

	let { projectId, onraised }: { projectId: number; onraised: () => void } = $props();

	let subject = $state('');
	let description = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await api.post(`/projects/${projectId}/disputes`, { subject, description });
			toast.success('Dispute raised. An administrator will review it.');
			onraised();
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={submit}>
	{#if error}<p class="form-error" role="alert">{error}</p>{/if}
	<Field label="Subject" bind:value={subject} required maxlength={200} />
	<Field label="What happened?" textarea bind:value={description} required maxlength={4000} hint="An administrator reads this. Raising a dispute does not pause the project or its payments." />
	<div><Button variant="primary" type="submit" loading={busy}>Raise dispute</Button></div>
</form>
