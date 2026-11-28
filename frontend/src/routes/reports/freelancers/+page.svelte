<script lang="ts">
	// Shows exactly what the database view returns, one row per freelancer.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');

	const columns: Column[] = [
		{ key: 'full_name', label: 'Freelancer', href: (row: Row) => `/reports/freelancers/${row.freelancer_id}`, sub: (row: Row) => row.country },
		{ key: 'proposals_sent', label: 'Proposals sent', kind: 'number' },
		{ key: 'projects_won', label: 'Won', kind: 'number' },
		{ key: 'projects_completed', label: 'Completed', kind: 'number' },
		{ key: 'total_earned', label: 'Earned after fee', kind: 'money' },
		{ key: 'avg_rating', label: 'Rating', kind: 'rating' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/reports/freelancers');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Freelancer report" description="Activity, earnings and rating for every freelancer. Choose a name for the full report on that person." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		<div class="panel-head">
			<span class="muted small">{rows.length} rows</span>
			<span class="source-note">From <code>vw_freelancer_project_summary</code></span>
		</div>
		<DataTable {rows} {columns} />
	</section>
{/if}
