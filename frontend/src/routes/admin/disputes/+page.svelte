<script lang="ts">
	// Administrators review disputes and record the outcome.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import Field from '#lib/components/Field.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Select from '#lib/components/Select.svelte';
	import { date } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Row } from '#lib/types.ts';

	let disputes = $state<Row[] | null>(null);
	let error = $state('');
	let filter = $state('');

	// The dispute being handled in the dialog.
	let handling = $state<Row | null>(null);
	let newStatus = $state('Under Review');
	let note = $state('');
	let formError = $state('');
	let saving = $state(false);

	let needsNote = $derived(newStatus === 'Resolved' || newStatus === 'Rejected');

	async function load() {
		try {
			disputes = await api.get<Row[]>('/admin/disputes', { status: filter });
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	function open(dispute: Row) {
		handling = dispute;
		newStatus = dispute.status === 'Open' ? 'Under Review' : dispute.status;
		note = dispute.resolution_note ?? '';
		formError = '';
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		if (!handling) return;
		formError = '';
		saving = true;
		try {
			await api.put(`/admin/disputes/${handling.dispute_id}`, { status: newStatus, resolution_note: note });
			toast.success(`Dispute marked as ${newStatus.toLowerCase()}.`);
			handling = null;
			await load();
		} catch (caught) {
			formError = errorMessage(caught);
		} finally {
			saving = false;
		}
	}

	onMount(load);
</script>

<PageHeader title="Disputes" description="Recording an outcome does not change the project or its payments. To stop a project, open it and cancel it." />

<div class="stack">
	<div class="panel filters">
		<div>
			<Select label="Status" bind:value={filter} options={[{ value: '', label: 'Any status' }, { value: 'Open', label: 'Open' }, { value: 'Under Review', label: 'Under Review' }, { value: 'Resolved', label: 'Resolved' }, { value: 'Rejected', label: 'Rejected' }]} onchange={() => load()} />
		</div>
	</div>

	{#if error}
		<p class="form-error" role="alert">{error}</p>
	{:else if disputes === null}
		<p class="muted">Loading…</p>
	{:else if disputes.length === 0}
		<section class="panel"><EmptyState title="No disputes with this status" /></section>
	{:else}
		<ul class="list">
			{#each disputes as dispute (dispute.dispute_id)}
				<li class="panel">
					<div class="row-between">
						<h2>{dispute.subject}</h2>
						<Badge status={dispute.status} />
					</div>
					<p class="muted small">
						On <a href="/projects/{dispute.project_id}">{dispute.project_title}</a>
						(<span>{dispute.project_status.toLowerCase()}</span>), raised by {dispute.raised_by_name}
						({dispute.raised_by_role}) on {date(dispute.created_at)}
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
					<div>
						<Button small onclick={() => open(dispute)}>
							{dispute.status === 'Resolved' || dispute.status === 'Rejected' ? 'Change outcome' : 'Handle dispute'}
						</Button>
					</div>
				</li>
			{/each}
		</ul>
	{/if}
</div>

<Modal title="Handle dispute" bind:open={() => handling !== null, (isOpen) => { if (!isOpen) handling = null; }}>
	<form class="form" onsubmit={save}>
		{#if formError}<p class="form-error" role="alert">{formError}</p>{/if}
		<p class="small muted">{handling?.subject}</p>
		<div>
			<Select label="Status" bind:value={newStatus} options={[{ value: 'Open', label: 'Open' }, { value: 'Under Review', label: 'Under Review' }, { value: 'Resolved', label: 'Resolved' }, { value: 'Rejected', label: 'Rejected' }]} />
			<p class="hint">Resolved means the complaint was upheld or settled. Rejected means it was not upheld.</p>
		</div>
		<Field label="Outcome note" textarea rows={4} bind:value={note} required={needsNote} maxlength={2000} hint="Both sides can read this." />
		<div class="row">
			<Button variant="primary" type="submit" loading={saving}>Save outcome</Button>
			<Button onclick={() => (handling = null)}>Discard</Button>
		</div>
	</form>
</Modal>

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
