<script lang="ts">
	// The projects this client has posted.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import ProjectTable from '#lib/components/ProjectTable.svelte';
	import type { ProjectSummary } from '#lib/types.ts';

	let projects = $state<ProjectSummary[] | null>(null);
	let error = $state('');

	onMount(async () => {
		try {
			projects = (await api.get<{ items: ProjectSummary[] }>('/projects', { mine: 1, limit: 100 })).items;
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="My projects">
	{#snippet actions()}
		<Button variant="primary" href="/projects/new">Post a project</Button>
	{/snippet}
</PageHeader>

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if projects === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		{#if projects.length === 0}
			<EmptyState title="You have not posted a project yet" text="Describe the AI work you need and freelancers will send proposals.">
				<Button variant="primary" href="/projects/new">Post a project</Button>
			</EmptyState>
		{:else}
			<ProjectTable {projects} />
		{/if}
	</section>
{/if}
