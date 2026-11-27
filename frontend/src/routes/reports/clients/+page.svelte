<script lang="ts">
	// Shows exactly what the database view returns, one row per client.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');

	const columns: Column[] = [
		{ key: 'client_name', label: 'Client', href: (row: Row) => `/clients/${row.client_id}`, sub: (row: Row) => row.client_type },
		{ key: 'total_projects', label: 'Projects', kind: 'number' },
		{ key: 'open_projects', label: 'Open', kind: 'number' },
		{ key: 'in_progress_projects', label: 'In progress', kind: 'number' },
		{ key: 'completed_projects', label: 'Completed', kind: 'number' },
		{ key: 'cancelled_projects', label: 'Cancelled', kind: 'number' },
		{ key: 'total_spent', label: 'Total paid', kind: 'money' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/reports/clients');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Client report" description="Projects by status and total paid for every client." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		<div class="panel-head">
			<span class="muted small">{rows.length} rows</span>
			<span class="source-note">From <code>vw_client_project_summary</code></span>
		</div>
		<DataTable {rows} {columns} />
	</section>
{/if}
