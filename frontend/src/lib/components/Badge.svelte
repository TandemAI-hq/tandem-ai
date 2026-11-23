<script lang="ts">
	// Shows a status as a small tonal label
	import { statusTone } from '#lib/format.ts';

	let { status }: { status: string } = $props();
	let tone = $derived(statusTone(status));
</script>

<span class="badge {tone}">{status}</span>

<style>
	.badge {
		display: inline-flex;
		align-items: center;
		height: 1.5rem;
		padding: 0 var(--space-2);
		border-radius: var(--shape-sm);
		
		/* label-medium */
		font-size: 0.75rem;
		font-weight: 500;
		letter-spacing: 0.04em;
		white-space: nowrap;
	}
	.info {
		background: var(--md-sys-color-secondary-container);
		color: var(--md-sys-color-on-secondary-container);
	}
	.progress {
		background: var(--app-warning-container);
		color: var(--app-on-warning-container);
	}
	.success {
		background: var(--app-success-container);
		color: var(--app-on-success-container);
	}
	.danger {
		background: var(--md-sys-color-error-container);
		color: var(--md-sys-color-on-error-container);
	}
	.neutral {
		background: var(--md-sys-color-surface-container-highest);
		color: var(--md-sys-color-on-surface-variant);
	}
</style>
