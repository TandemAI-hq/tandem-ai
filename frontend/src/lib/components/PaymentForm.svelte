<script lang="ts">
	// The client records a payment to the freelancer.
	import { api, errorMessage } from '#lib/api.ts';
	import { money } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import Button from './Button.svelte';
	import Field from './Field.svelte';
	import Select from './Select.svelte';

	interface Props {
		assignmentId: number;
		outstanding: number;
		onpaid: () => void;
	}

	let { assignmentId, outstanding, onpaid }: Props = $props();

	let amount = $state<number | null>(null);
	let method = $state('Card');
	const methods = ['Card', 'Bank Transfer', 'PayPal'].map((name) => ({ value: name, label: name }));
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		busy = true;
		try {
			await api.post(`/assignments/${assignmentId}/payments`, { amount: Number(amount), method });
			toast.success(`Payment of ${money(Number(amount))} recorded.`);
			onpaid();
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={submit}>
	{#if error}<p class="form-error" role="alert">{error}</p>{/if}
	<Field label="Amount (USD)" type="number" bind:value={amount} required min="0.01" max={outstanding} step="0.01" hint="Up to {money(outstanding)} is outstanding." />
	<Select label="Payment method" bind:value={method} options={methods} required />
	<div class="row">
		<Button variant="primary" type="submit" loading={busy}>Record payment</Button>
		<Button variant="quiet" onclick={() => (amount = outstanding)}>Pay the full {money(outstanding)}</Button>
	</div>
</form>
