<script lang="ts">
	// Shows a rating out of five as stars. With `onchange` it becomes a picker.
	import IconButton from './IconButton.svelte';

	interface Props {
		value: number;
		onchange?: (value: number) => void;
		showNumber?: boolean;
	}

	let { value, onchange, showNumber = false }: Props = $props();
	const stars = [1, 2, 3, 4, 5];
</script>

{#if onchange}
	<div class="picker" role="group" aria-label="Rating">
		{#each stars as star}
			<span class:chosen={star <= value}>
				<IconButton icon="star" label="{star} out of 5" filled={star <= value} aria-pressed={value === star} onclick={() => onchange(star)} />
			</span>
		{/each}
	</div>
{:else}
	<span class="stars" role="img" aria-label="{value.toFixed(1)} out of 5">
		{#each stars as star}<md-icon aria-hidden="true" class:filled={star <= Math.round(value)}>star</md-icon>{/each}
		{#if showNumber}<span class="number">{value.toFixed(1)}</span>{/if}
	</span>
{/if}

<style>
	.stars {
		display: inline-flex;
		align-items: center;
		color: var(--md-sys-color-outline-variant);
		--md-icon-size: 18px;
		vertical-align: middle;
	}
	.stars .filled {
		color: var(--app-warning);
		font-variation-settings: 'FILL' 1;
	}
	.number {
		margin-left: var(--space-2);
		color: var(--md-sys-color-on-surface-variant);
		font-size: 0.875rem;
		font-variant-numeric: tabular-nums;
	}
	.picker {
		display: flex;
		--md-icon-button-icon-size: 32px;
		--md-icon-button-icon-color: var(--md-sys-color-outline);
	}
	.picker .chosen {
		--md-icon-button-icon-color: var(--app-warning);
		--md-icon-button-hover-icon-color: var(--app-warning);
		--md-icon-button-focus-icon-color: var(--app-warning);
		--md-icon-button-pressed-icon-color: var(--app-warning);
	}
</style>
