<script lang="ts">
	// Administrators monitor every project, its freelancer and its payments.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Select from '#lib/components/Select.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');
	let status = $state('');

	let shown = $derived((rows ?? []).filter((row) => !status || row.status === status));

	const columns: Column[] = [
		{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}`, sub: (row: Row) => row.client_name },
		{ key: 'status', label: 'Status', kind: 'status' },
		{ key: 'posted_date', label: 'Posted', kind: 'date' },
		{ key: 'proposal_count', label: 'Proposals', kind: 'number' },
		{ key: 'freelancer_name', label: 'Freelancer' },
		{ key: 'agreed_amount', label: 'Agreed', kind: 'money' },
		{ key: 'outstanding_amount', label: 'Outstanding', kind: 'money' },
		{ key: 'payment_status', label: 'Payment', kind: 'status' }
	];

	onMount(async () => {
		try {
			rows = await api.get<Row[]>('/admin/projects');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="Projects" description="Open a project to see its proposals, or to complete or cancel it on a client's behalf." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<div class="stack">
		<div class="panel filters">
			<div>
				<Select label="Status" bind:value={status} options={[{ value: '', label: 'Any status' }, { value: 'Open', label: 'Open' }, { value: 'In Progress', label: 'In Progress' }, { value: 'Completed', label: 'Completed' }, { value: 'Cancelled', label: 'Cancelled' }]} />
			</div>
		</div>
		<section class="panel panel-flush">
			<DataTable rows={shown} {columns} emptyTitle="No projects with this status" />
		</section>
		<p class="muted small">{shown.length} of {rows.length} projects</p>
	</div>
{/if}
