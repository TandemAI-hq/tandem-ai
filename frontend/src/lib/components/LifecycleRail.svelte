<script lang="ts">
	// The path a project travels: posted, freelancer assigned, completed.
	// This is the platform's core idea, so it is shown the same way everywhere.
	import { date } from '#lib/format.ts';

	interface Props {
		status: string;
		posted?: string | null;
		assigned?: string | null;
		completed?: string | null;
	}

	let { status, posted, assigned, completed }: Props = $props();

	// How many of the three stages have been reached.
	let reached = $derived(status === 'Completed' ? 3 : assigned ? 2 : 1);
	let cancelled = $derived(status === 'Cancelled');

	let steps = $derived([
		{ name: 'Posted', when: posted },
		{ name: 'Freelancer assigned', when: assigned },
		{ name: 'Completed', when: completed }
	]);
</script>

<ol class="rail" aria-label="Project progress: {status}">
	{#each steps as step, index}
		{@const done = index < reached}
		<li class:done>
			<span class="dot" aria-hidden="true">
				{#if done}<md-icon>check</md-icon>{/if}
			</span>
			<span class="name">{step.name}</span>
			<span class="when">
				{#if done && step.when}{date(step.when)}{:else if done}Done{:else if cancelled}Not reached{:else}Waiting{/if}
			</span>
		</li>
	{/each}
	{#if cancelled}
		<li class="stop">
			<span class="dot" aria-hidden="true"><md-icon>close</md-icon></span>
			<span class="name">Cancelled</span>
			<span class="when">No further work</span>
		</li>
	{/if}
</ol>

<style>
	.rail {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-auto-flow: column;
		grid-auto-columns: 1fr;
	}
	li {
		position: relative;
		padding-top: 2rem;
		padding-right: var(--space-3);
		display: flex;
		flex-direction: column;
		color: var(--md-sys-color-on-surface-variant);
	}
	/* The line joining this step to the next one. */
	li::before {
		content: '';
		position: absolute;
		top: 0.6875rem;
		left: 1.5rem;
		right: 0;
		height: 2px;
		background: var(--md-sys-color-outline-variant);
	}
	li:last-child::before {
		display: none;
	}
	.dot {
		position: absolute;
		top: 0;
		left: 0;
		width: 1.5rem;
		height: 1.5rem;
		border-radius: 50%;
		border: 2px solid var(--md-sys-color-outline);
		display: grid;
		place-items: center;
		--md-icon-size: 16px;
	}
	/* title-small */
	.name {
		font-size: 0.875rem;
		line-height: 1.25rem;
		font-weight: 500;
	}
	/* body-small */
	.when {
		font-size: 0.75rem;
		line-height: 1rem;
		font-variant-numeric: tabular-nums;
	}

	li.done {
		color: var(--md-sys-color-on-surface);
	}
	li.done .dot {
		background: var(--md-sys-color-primary);
		border-color: var(--md-sys-color-primary);
		color: var(--md-sys-color-on-primary);
	}
	/* The line is coloured only when the step after it has been reached too. */
	li.done:has(+ li.done)::before {
		background: var(--md-sys-color-primary);
	}
	li.stop {
		color: var(--md-sys-color-error);
	}
	li.stop .dot {
		background: var(--md-sys-color-error);
		border-color: var(--md-sys-color-error);
		color: var(--md-sys-color-on-error);
	}

	@media (max-width: 34rem) {
		.rail {
			grid-auto-flow: row;
			gap: var(--space-4);
		}
		li {
			padding-top: 0;
			padding-left: 2.25rem;
		}
		li::before {
			top: 1.5rem;
			bottom: -1rem;
			left: 0.6875rem;
			right: auto;
			width: 2px;
			height: auto;
		}
	}
</style>
