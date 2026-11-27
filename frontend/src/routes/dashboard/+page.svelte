<script lang="ts">
	// A few headline numbers and recent projects, chosen for the user's role.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import ProjectTable from '#lib/components/ProjectTable.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import { session } from '#lib/session.svelte.ts';
	import type { ProjectSummary, Stat } from '#lib/types.ts';

	interface Dashboard {
		stats: Stat[];
		recent_title: string;
		recent_projects: ProjectSummary[];
	}

	let data = $state<Dashboard | null>(null);
	let error = $state('');

	onMount(async () => {
		try {
			data = await api.get<Dashboard>('/dashboard');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});

	let firstName = $derived(session.user?.display_name.split(' ')[0] ?? '');
</script>

<PageHeader title="Hello, {firstName}">
	{#snippet actions()}
		{#if session.is('client')}
			<Button variant="primary" href="/projects/new">Post a project</Button>
		{:else if session.is('freelancer')}
			<Button variant="primary" href="/projects">Find projects</Button>
		{:else}
			<Button variant="primary" href="/reports">Open reports</Button>
		{/if}
	{/snippet}
</PageHeader>

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if data}
	<div class="stack-lg">
		<div class="tiles">
			{#each data.stats as stat}<StatTile {stat} />{/each}
		</div>

		<section class="panel panel-flush">
			<div class="panel-head">
				<h2>{data.recent_title}</h2>
				<a class="small" href={session.is('client') ? '/my-projects' : '/projects'}>See all</a>
			</div>
			{#if data.recent_projects.length > 0}
				<ProjectTable projects={data.recent_projects} />
			{:else if session.is('client')}
				<EmptyState title="You have not posted a project yet" text="Describe the AI work you need and freelancers will send proposals.">
					<Button variant="primary" href="/projects/new">Post a project</Button>
				</EmptyState>
			{:else}
				<EmptyState title="No projects to show" />
			{/if}
		</section>
	</div>
{:else}
	<p class="muted">Loading…</p>
{/if}

