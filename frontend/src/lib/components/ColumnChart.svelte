<script lang="ts">
	// Columns for a value over time (for example payments per month).
	// A single series, so there is no legend: the heading above names it.
	// Hovering or tabbing to a column shows its details in a small tooltip;
	// the same figures are always available in the table next to the chart.
	interface Item {
		label: string;
		value: number;
		/** Lines shown in the tooltip under the value. */
		details?: string[];
	}

	interface Props {
		items: Item[];
		format?: (value: number) => string;
		label: string;
	}

	let { items, format = (value) => String(value), label }: Props = $props();

	let active = $state<number | null>(null);

	// Round the top of the scale up to a tidy number, and draw four gridlines.
	let top = $derived.by(() => {
		const max = Math.max(1, ...items.map((item) => item.value));
		const step = Math.pow(10, Math.floor(Math.log10(max)));
		return Math.ceil(max / step) * step;
	});
	let ticks = $derived([1, 0.75, 0.5, 0.25, 0].map((share) => top * share));
</script>

<div class="chart" role="group" aria-label={label}>
	<div class="plot">
		<div class="grid" aria-hidden="true">
			{#each ticks as tick}
				<div class="gridline"><span>{format(tick)}</span></div>
			{/each}
		</div>
		<ul class="columns">
			{#each items as item, index}
				<li>
					<button
						type="button"
						class="hit"
						aria-label="{item.label}: {format(item.value)}{item.details ? ', ' + item.details.join(', ') : ''}"
						onpointerenter={() => (active = index)}
						onpointerleave={() => (active = null)}
						onfocus={() => (active = index)}
						onblur={() => (active = null)}
					>
						<span class="column" style:height="{(item.value / top) * 100}%"></span>
					</button>
					{#if active === index}
						<div class="tooltip" role="presentation">
							<strong>{format(item.value)}</strong>
							<span>{item.label}</span>
							{#each item.details ?? [] as detail}<span>{detail}</span>{/each}
						</div>
					{/if}
				</li>
			{/each}
		</ul>
	</div>
	<ul class="labels" aria-hidden="true">
		{#each items as item}<li>{item.label}</li>{/each}
	</ul>
</div>

<style>
	.chart {
		--axis-width: 4.5rem;
		font-size: 0.75rem;
		line-height: 1rem;
		color: var(--md-sys-color-on-surface-variant);
	}
	.plot {
		position: relative;
		height: 14rem;
		margin-left: var(--axis-width);
	}
	.grid {
		position: absolute;
		inset: 0;
		display: flex;
		flex-direction: column;
		justify-content: space-between;
	}
	.gridline {
		position: relative;
		border-top: 1px solid var(--md-sys-color-outline-variant);
		height: 0;
	}
	.gridline:last-child {
		border-top-color: var(--md-sys-color-outline); /* the baseline */
	}
	.gridline span {
		position: absolute;
		right: calc(100% + var(--space-2));
		top: -0.6em;
		white-space: nowrap;
		font-variant-numeric: tabular-nums;
	}
	.columns,
	.labels {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: 1fr;
	}
	.columns {
		position: absolute;
		inset: 0;
	}
	.columns li {
		position: relative;
		height: 100%;
	}
	/* The button fills the whole slot, so the target is far bigger than the mark. */
	.hit {
		width: 100%;
		height: 100%;
		background: none;
		border: none;
		padding: 0;
		display: flex;
		align-items: flex-end;
		justify-content: center;
		cursor: default;
	}
	.column {
		width: min(24px, 60%);
		min-height: 2px;
		background: var(--md-sys-color-primary);
		/* Rounded at the data end, square at the baseline. */
		border-radius: 4px 4px 0 0;
	}
	.hit:hover .column,
	.hit:focus-visible .column {
		background: var(--md-sys-color-on-primary-container);
	}
	.tooltip {
		position: absolute;
		bottom: 100%;
		left: 50%;
		transform: translate(-50%, -4px);
		background: var(--md-sys-color-inverse-surface);
		color: var(--md-sys-color-inverse-on-surface);
		border-radius: var(--shape-xs);
		padding: var(--space-2) var(--space-3);
		display: flex;
		flex-direction: column;
		white-space: nowrap;
		z-index: 5;
		pointer-events: none;
		font-size: 0.75rem;
	}
	.tooltip strong {
		font-size: 0.875rem;
		font-variant-numeric: tabular-nums;
	}
	.labels {
		margin: var(--space-2) 0 0 var(--axis-width);
		text-align: center;
		color: var(--md-sys-color-on-surface-variant);
	}
</style>
