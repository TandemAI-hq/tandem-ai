<script lang="ts">
	// How much of the agreed amount has been paid: a Material linear progress
	// bar (<md-linear-progress>) with the figures written underneath.
	import { money } from '#lib/format.ts';

	let { agreed, paid }: { agreed: number; paid: number } = $props();

	let share = $derived(agreed > 0 ? Math.min(1, paid / agreed) : 0);
	let percent = $derived(Math.round(share * 100));
	let outstanding = $derived(Math.max(0, agreed - paid));
</script>

<div class="meter">
	<md-linear-progress value={share} class:full={share === 1} aria-label="{percent}% of the agreed amount paid"></md-linear-progress>
	<div class="figures">
		<span><strong>{money(paid)}</strong> paid</span>
		<span>{money(outstanding)} outstanding</span>
	</div>
</div>

<style>
	md-linear-progress {
		width: 100%;
		--md-linear-progress-track-height: 8px;
		--md-linear-progress-active-indicator-height: 8px;
		--md-linear-progress-track-shape: var(--shape-full);
		--md-linear-progress-active-indicator-color: var(--md-sys-color-primary);
		--md-linear-progress-track-color: var(--md-sys-color-surface-container-highest);
		border-radius: var(--shape-full);
		overflow: hidden;
	}
	md-linear-progress.full {
		--md-linear-progress-active-indicator-color: var(--app-success);
	}
	.figures {
		display: flex;
		justify-content: space-between;
		gap: var(--space-3);
		margin-top: var(--space-2);
		font-size: 0.875rem;
		line-height: 1.25rem;
		color: var(--md-sys-color-on-surface-variant);
		font-variant-numeric: tabular-nums;
	}
	strong {
		color: var(--md-sys-color-on-surface);
		font-weight: 500;
	}
</style>
