<script lang="ts">
	// The title at the top of a page, with optional buttons on the right.
	import type { Snippet } from 'svelte';

	interface Props {
		title: string;
		description?: string;
		actions?: Snippet;
	}

	let { title, description, actions }: Props = $props();
</script>

<svelte:head>
	<title>{title} | Tandem AI</title>
</svelte:head>

<header class="page-header">
	<div>
		<h1>{title}</h1>
		{#if description}<p class="muted">{description}</p>{/if}
	</div>
	{#if actions}<div class="row">{@render actions()}</div>{/if}
</header>

<style>
	.page-header {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		gap: var(--space-4);
		flex-wrap: wrap;
		margin-bottom: var(--space-5);
	}
	p {
		margin-top: var(--space-1);
		max-width: 64ch;
	}
</style>
