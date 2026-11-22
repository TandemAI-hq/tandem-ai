<script lang="ts">
	// A Material 3 checkbox (<md-checkbox>) with its label.
	import type { Snippet } from 'svelte';

	interface Props {
		checked: boolean;
		onchange: (checked: boolean) => void;
		children: Snippet;
	}

	let { checked, onchange, children }: Props = $props();
</script>

<label class="option">
	<md-checkbox touch-target="wrapper" {checked} onchange={(event: Event) => onchange((event.target as HTMLInputElement).checked)}></md-checkbox>
	<span>{@render children()}</span>
</label>

<style>
	.option {
		display: flex;
		align-items: center;
		gap: var(--space-1);
		margin: 0;
		font-weight: 400;
		font-size: 1rem;
		line-height: 1.5rem;
		cursor: pointer;
		min-height: 3rem;
	}
</style>
