<script lang="ts">
	// Browse every project, with filters.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Field from '#lib/components/Field.svelte';
	import Select from '#lib/components/Select.svelte';
	import ProjectTable from '#lib/components/ProjectTable.svelte';
	import { session } from '#lib/session.svelte.ts';
	import type { Category, ProjectSummary, Skill } from '#lib/types.ts';

	const pageSize = 10;

	let categories = $state<Category[]>([]);
	let skills = $state<Skill[]>([]);
	let projects = $state<ProjectSummary[]>([]);
	let total = $state(0);
	let offset = $state(0);
	let error = $state('');
	let loading = $state(true);

	// Filters. Freelancers start with open projects, since those are the ones they can bid on.
	let q = $state('');
	let status = $state(session.is('freelancer') ? 'Open' : '');
	let categoryId = $state('');
	let skillId = $state('');

	// Only offer skills from the chosen area.
	let skillOptions = $derived(categoryId ? skills.filter((skill) => skill.category_id === Number(categoryId)) : skills);

	async function load() {
		loading = true;
		error = '';
		try {
			const result = await api.get<{ items: ProjectSummary[]; total: number }>('/projects', {
				q,
				status,
				category_id: categoryId,
				skill_id: skillId,
				limit: pageSize,
				offset
			});
			projects = result.items;
			total = result.total;
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			loading = false;
		}
	}

	function applyFilters(event?: SubmitEvent) {
		event?.preventDefault();
		offset = 0;
		load();
	}

	function clearFilters() {
		q = '';
		status = '';
		categoryId = '';
		skillId = '';
		applyFilters();
	}

	function goTo(newOffset: number) {
		offset = newOffset;
		load();
	}

	onMount(async () => {
		[categories, skills] = await Promise.all([api.get<Category[]>('/categories'), api.get<Skill[]>('/skills')]);
		load();
	});

	let hasFilters = $derived(Boolean(q || status || categoryId || skillId));
</script>

<PageHeader title={session.is('freelancer') ? 'Find projects' : 'All projects'} description="Search by keyword, or narrow the list by status, AI area and required skill.">
	{#snippet actions()}
		{#if session.is('client')}<Button variant="primary" href="/projects/new">Post a project</Button>{/if}
	{/snippet}
</PageHeader>

<div class="stack">
	<form class="panel filters" onsubmit={applyFilters}>
		<div>
			<Field label="Keyword" type="search" icon="search" bind:value={q} placeholder="chatbot, forecasting…" />
		</div>
		<div>
			<Select label="Status" bind:value={status} options={[{ value: '', label: 'Any status' }, { value: 'Open', label: 'Open' }, { value: 'In Progress', label: 'In Progress' }, { value: 'Completed', label: 'Completed' }, { value: 'Cancelled', label: 'Cancelled' }]} onchange={() => applyFilters()} />
		</div>
		<div>
			<Select label="AI area" bind:value={categoryId} options={[{ value: '', label: 'Any area' }, ...categories.map((category) => ({ value: String(category.category_id), label: category.category_name }))]} onchange={() => { skillId = ''; applyFilters(); }} />
		</div>
		<div>
			<Select label="Required skill" bind:value={skillId} options={[{ value: '', label: 'Any skill' }, ...skillOptions.map((skill) => ({ value: String(skill.skill_id), label: skill.skill_name }))]} onchange={() => applyFilters()} />
		</div>
		<div class="row">
			<Button variant="primary" type="submit">Search</Button>
			{#if hasFilters}<Button variant="quiet" onclick={clearFilters}>Clear filters</Button>{/if}
		</div>
	</form>

	{#if error}<p class="form-error" role="alert">{error}</p>{/if}

	<section class="panel panel-flush">
		{#if loading && projects.length === 0}
			<p class="muted pad">Loading…</p>
		{:else if projects.length === 0}
			<EmptyState title="No projects match these filters" text="Try a different keyword or remove a filter.">
				<Button onclick={clearFilters}>Clear filters</Button>
			</EmptyState>
		{:else}
			<ProjectTable {projects} />
		{/if}
	</section>

	{#if total > 0}
		<div class="row-between">
			<p class="muted small" aria-live="polite">
				Showing {offset + 1} to {Math.min(offset + pageSize, total)} of {total} projects
			</p>
			<div class="row">
				<Button small disabled={offset === 0} onclick={() => goTo(Math.max(0, offset - pageSize))}>Previous</Button>
				<Button small disabled={offset + pageSize >= total} onclick={() => goTo(offset + pageSize)}>Next</Button>
			</div>
		</div>
	{/if}
</div>

<style>
	.pad {
		padding: var(--space-5);
	}
</style>
