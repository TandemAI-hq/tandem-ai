<script lang="ts">
	// Every payment on the platform. View only: payments are never edited.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');

	let completed = $derived((rows ?? []).filter((row) => row.status === 'Completed'));
	let total = $derived(completed.reduce((sum, row) => sum + row.amount, 0));

	const columns: Column[] = [
		{ key: 'payment_date', label: 'Date', kind: 'date' },
		{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}` },
		{ key: 'client_name', label: 'Paid by' },
		{ key: 'freelancer_name', label: 'Paid to' },
		{ key: 'method', label: 'Method' },
		{ key: 'amount', label: 'Amount', kind: 'money' },
		{ key: 'status', label: 'Status', kind: 'status' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/admin/payments');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Payments" description="Only completed payments count towards a project's paid amount. Pending and failed payments are listed for reference." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<div class="stack-lg">
		<div class="tiles">
			<StatTile stat={{ label: 'Completed payments', value: completed.length, kind: 'number' }} />
			<StatTile stat={{ label: 'Total paid', value: total, kind: 'money' }} />
			<StatTile stat={{ label: 'Platform revenue (10%)', value: Math.round(total * 10) / 100, kind: 'money' }} />
		</div>
		<section class="panel panel-flush">
			<DataTable {rows} {columns} emptyTitle="No payments yet" />
		</section>
	</div>
{/if}

