<script lang="ts">
	// Shows exactly what the database view returns, one row per assigned project.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');

	const columns: Column[] = [
		{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}`, sub: (row: Row) => `${row.client_name} with ${row.freelancer_name}` },
		{ key: 'project_status', label: 'Project', kind: 'status' },
		{ key: 'agreed_amount', label: 'Agreed', kind: 'money' },
		{ key: 'platform_fee', label: 'Platform fee', kind: 'money' },
		{ key: 'amount_paid', label: 'Paid', kind: 'money' },
		{ key: 'outstanding_amount', label: 'Outstanding', kind: 'money' },
		{ key: 'payment_status', label: 'Payment', kind: 'status' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/reports/payments');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Payment report" description="Agreed, paid and outstanding amounts for every project with an assigned freelancer." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		<div class="panel-head">
			<span class="muted small">{rows.length} rows</span>
			<span class="source-note">From <code>vw_project_payment_summary</code></span>
		</div>
		<DataTable {rows} {columns} />
	</section>
{/if}
