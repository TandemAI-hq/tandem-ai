<script lang="ts">
	// One headline number with its label, as a Material "filled card".
	import { statValue } from '#lib/format.ts';
	import type { Stat } from '#lib/types.ts';

	let { stat }: { stat: Stat } = $props();
</script>

<div class="tile">
	<p class="label-text">{stat.label}</p>
	<p class="value">{statValue(stat.value, stat.kind)}</p>
</div>

<style>
	.tile {
		background: var(--md-sys-color-surface-container-low);
		border-radius: var(--shape-md);
		padding: var(--space-4) var(--space-5);
	}
	/* label-large */
	.label-text {
		font-size: 0.875rem;
		line-height: 1.25rem;
		font-weight: 500;
		color: var(--md-sys-color-on-surface-variant);
	}
	/* headline-small */
	.value {
		font-size: 1.5rem;
		line-height: 2rem;
		font-variant-numeric: tabular-nums;
		margin-top: var(--space-1);
	}
</style>
