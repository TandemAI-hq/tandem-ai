<script lang="ts">
	// Administrators monitor every proposal on the platform.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Select from '#lib/components/Select.svelte';
	import type { Column, Row } from '#lib/types.ts';

	let rows = $state<Row[] | null>(null);
	let error = $state('');
	let status = $state('');

	const columns: Column[] = [
		{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}`, sub: (row: Row) => row.client_name },
		{ key: 'freelancer_name', label: 'Freelancer', href: (row: Row) => `/freelancers/${row.freelancer_id}` },
		{ key: 'bid_amount', label: 'Price', kind: 'money' },
		{ key: 'estimated_days', label: 'Days', kind: 'number' },
		{ key: 'submitted_at', label: 'Sent', kind: 'date' },
		{ key: 'status', label: 'Proposal', kind: 'status' },
		{ key: 'project_status', label: 'Project', kind: 'status' }
	];

	async function load() {
		try {
			rows = await api.get<Row[]>('/admin/proposals', { status });
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	onMount(load);
</script>

<PageHeader title="Proposals" description="Every proposal freelancers have sent, newest first." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if rows === null}
	<p class="muted">Loading…</p>
{:else}
	<div class="stack">
		<div class="panel filters">
			<div>
				<Select label="Status" bind:value={status} options={[{ value: '', label: 'Any status' }, { value: 'Pending', label: 'Pending' }, { value: 'Accepted', label: 'Accepted' }, { value: 'Rejected', label: 'Rejected' }, { value: 'Withdrawn', label: 'Withdrawn' }]} onchange={() => load()} />
			</div>
		</div>
		<section class="panel panel-flush">
			<DataTable {rows} {columns} emptyTitle="No proposals with this status" />
		</section>
		<p class="muted small">{rows.length} proposals</p>
	</div>
{/if}
