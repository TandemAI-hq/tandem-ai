<script lang="ts">
	// Asks "are you sure?" before something that cannot be undone.
	import Button from './Button.svelte';
	import Modal from './Modal.svelte';

	interface Props {
		open: boolean;
		title: string;
		message: string;
		confirmLabel: string;
		cancelLabel?: string;
		onconfirm: () => void | Promise<void>;
	}

	let { open = $bindable(), title, message, confirmLabel, cancelLabel = 'Keep it', onconfirm }: Props = $props();
	let busy = $state(false);

	async function confirm() {
		busy = true;
		try {
			await onconfirm();
		} finally {
			busy = false;
			open = false;
		}
	}
</script>

<Modal bind:open {title}>
	<p>{message}</p>
	<div class="actions">
		<Button variant="quiet" onclick={() => (open = false)}>{cancelLabel}</Button>
		<Button variant="danger" loading={busy} onclick={confirm}>{confirmLabel}</Button>
	</div>
</Modal>

<style>
	.actions {
		display: flex;
		justify-content: flex-end;
		flex-wrap: wrap;
		gap: var(--space-2);
		margin-top: var(--space-5);
	}
</style>
