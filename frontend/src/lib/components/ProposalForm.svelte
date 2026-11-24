<script lang="ts">
	// A freelancer's bid on an open project.
	import { api, errorMessage } from '#lib/api.ts';
	import { money } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import Button from './Button.svelte';
	import Field from './Field.svelte';

	interface Props {
		projectId: number;
		budget: number;
		onsubmitted: () => void;
	}

	let { projectId, budget, onsubmitted }: Props = $props();

	let bidAmount = $state<number | null>(null);
	let estimatedDays = $state<number | null>(null);
	let coverLetter = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await api.post(`/projects/${projectId}/proposals`, {
				bid_amount: Number(bidAmount),
				estimated_days: Number(estimatedDays),
				cover_letter: coverLetter
			});
			toast.success('Proposal sent.');
			onsubmitted();
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={submit}>
	{#if error}<p class="form-error" role="alert">{error}</p>{/if}
	<div class="form-row">
		<Field label="Your price (USD)" type="number" bind:value={bidAmount} required min="1" step="0.01" hint="The client's budget is {money(budget)}." />
		<Field label="Days you need" type="number" bind:value={estimatedDays} required min="1" step="1" />
	</div>
	<Field label="Cover letter" textarea bind:value={coverLetter} required placeholder="Say how you would approach the work and why you are a good fit." maxlength={4000} />
	<div><Button variant="primary" type="submit" loading={busy}>Send proposal</Button></div>
</form>
