<script lang="ts">
	// Shows exactly what the database view returns, one row per service.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');

	const columns: Column[] = [
		{ key: 'service_name', label: 'Service', sub: (row: Row) => row.category_name },
		{ key: 'base_price', label: 'Base price', kind: 'money' },
		{ key: 'project_count', label: 'Projects', kind: 'number' },
		{ key: 'completed_count', label: 'Completed', kind: 'number' },
		{ key: 'total_budget', label: 'Total budget', kind: 'money' },
		{ key: 'average_budget', label: 'Average budget', kind: 'money' },
		{ key: 'freelancer_count', label: 'Freelancers offering', kind: 'number' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/reports/services');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Service report" description="Demand and supply for each AI service: how many projects ask for it and how many freelancers offer it." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		<div class="panel-head">
			<span class="muted small">{rows.length} rows</span>
			<span class="source-note">From <code>vw_service_report</code></span>
		</div>
		<DataTable {rows} {columns} />
	</section>
{/if}
