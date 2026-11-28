<script lang="ts">
	// Horizontal bars for comparing a few named things (for example projects
	// per status). One colour for every bar: the label says which is which.
	// The value is printed at the end of each bar, so nothing depends on hovering.
	interface Item {
		label: string;
		value: number;
		/** Extra detail printed after the value. */
		detail?: string;
	}

	interface Props {
		items: Item[];
		format?: (value: number) => string;
		/** Read out by screen readers as the chart's name. */
		label: string;
	}

	let { items, format = (value) => String(value), label }: Props = $props();

	let max = $derived(Math.max(1, ...items.map((item) => item.value)));
</script>

<ul class="chart" aria-label={label}>
	{#each items as item}
		<li>
			<span class="name">{item.label}</span>
			<span class="track">
				<span class="bar" style:width="{(item.value / max) * 100}%"></span>
				<span class="value">{format(item.value)}</span>
				{#if item.detail}<span class="detail">{item.detail}</span>{/if}
			</span>
		</li>
	{/each}
</ul>

<style>
	.chart {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: max-content minmax(0, 1fr);
		gap: var(--space-3) var(--space-4);
		align-items: center;
		font-size: 0.875rem;
	}
	li {
		display: grid;
		grid-template-columns: subgrid;
		grid-column: 1 / -1;
		align-items: center;
		border-radius: 4px;
	}
	.name {
		color: var(--md-sys-color-on-surface-variant);
	}
	.track {
		display: flex;
		align-items: center;
		gap: var(--space-2);
		/* The baseline all bars grow from. */
		border-left: 1px solid var(--md-sys-color-outline);
		padding: 3px 0;
	}
	.bar {
		height: 14px;
		min-width: 2px;
		background: var(--md-sys-color-primary);
		/* Rounded at the data end, square at the baseline. */
		border-radius: 0 4px 4px 0;
	}
	.value {
		font-variant-numeric: tabular-nums;
		font-weight: 500;
		color: var(--md-sys-color-on-surface);
		white-space: nowrap;
	}
	.detail {
		color: var(--md-sys-color-on-surface-variant);
		font-size: 0.75rem;
		white-space: nowrap;
	}
	li:hover .bar {
		background: var(--md-sys-color-on-primary-container);
	}
</style>
