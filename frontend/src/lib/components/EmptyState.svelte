<script lang="ts">
	// Shown when a list has nothing in it: says why, and what to do next.
	import type { Snippet } from 'svelte';

	interface Props {
		title: string;
		text?: string;
		icon?: string;
		children?: Snippet;
	}

	let { title, text, icon = 'inbox', children }: Props = $props();
</script>

<div class="empty">
	<md-icon aria-hidden="true">{icon}</md-icon>
	<h3>{title}</h3>
	{#if text}<p class="muted small">{text}</p>{/if}
	{#if children}<div class="action">{@render children()}</div>{/if}
</div>

<style>
	.empty {
		padding: var(--space-6) var(--space-5);
		text-align: center;
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: var(--space-1);
	}
	md-icon {
		--md-icon-size: 40px;
		color: var(--md-sys-color-outline);
		margin-bottom: var(--space-2);
	}
	.action {
		margin-top: var(--space-4);
	}
</style>
