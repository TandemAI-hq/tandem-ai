<script lang="ts">
	// Disputes I raised, and disputes on my projects.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import { date } from '#lib/format.ts';
	import { session } from '#lib/session.svelte.ts';
	import type { Row } from '#lib/types.ts';

	let disputes = $state<Row[] | null>(null);
	let error = $state('');

	onMount(async () => {
		try {
			disputes = await api.get<Row[]>('/disputes/mine');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Disputes" description="To raise a dispute, open the project and choose Raise a dispute. An administrator reviews each one." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if disputes === null}
	<p class="muted">Loading…</p>
{:else if disputes.length === 0}
	<section class="panel"><EmptyState title="No disputes" text="Nothing has been raised on your projects." /></section>
{:else}
	<ul class="list">
		{#each disputes as dispute (dispute.dispute_id)}
			<li class="panel">
				<div class="row-between">
					<h2>{dispute.subject}</h2>
					<Badge status={dispute.status} />
				</div>
				<p class="muted small">
					On <a href="/projects/{dispute.project_id}">{dispute.project_title}</a>, raised by
					{dispute.raised_by_account_id === session.user?.account_id ? 'you' : dispute.raised_by_name}
					on {date(dispute.created_at)}
				</p>
				<p class="prose">{dispute.description}</p>
				{#if dispute.resolution_note}
					<div class="outcome">
						<h3>Outcome</h3>
						<p class="prose">{dispute.resolution_note}</p>
						{#if dispute.resolved_by_name}
							<p class="muted small">{dispute.resolved_by_name}, {date(dispute.resolved_at)}</p>
						{/if}
					</div>
				{/if}
			</li>
		{/each}
	</ul>
{/if}

<style>
	.list {
		list-style: none;
		margin: 0;
		padding: 0;
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}
	.list li {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
	}
	.outcome {
		background: var(--md-sys-color-surface-container);
		border-radius: var(--shape-sm);
		padding: var(--space-3) var(--space-4);
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
	}
</style>
