<script lang="ts">
	// A Material 3 dialog (<md-dialog>). It traps focus, closes on Escape or
	// a click outside, and animates open and closed.
	import type { Snippet } from 'svelte';

	interface Props {
		open: boolean;
		title: string;
		children: Snippet;
	}

	let { open = $bindable(), title, children }: Props = $props();
</script>

<md-dialog {open} onclosed={() => (open = false)}>
	<div slot="headline">{title}</div>
	<div slot="content" class="content">
		<!-- The content is only built while the dialog is open, so forms start fresh each time. -->
		{#if open}{@render children()}{/if}
	</div>
</md-dialog>

<style>
	md-dialog {
		width: min(35rem, calc(100vw - 2rem));
		max-height: min(90vh, 48rem);
	}
	.content {
		/* Room for the outline label of the first text field, which sits on the border. */
		padding-top: var(--space-2);
	}
</style>
