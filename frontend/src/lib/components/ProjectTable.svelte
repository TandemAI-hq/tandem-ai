<script lang="ts">
	// A list of projects, used on the dashboard and the browse pages.
	import { date, money } from '#lib/format.ts';
	import type { ProjectSummary } from '#lib/types.ts';
	import Badge from './Badge.svelte';

	let { projects }: { projects: ProjectSummary[] } = $props();
</script>

<div class="table-wrap">
	<table>
		<thead>
			<tr>
				<th scope="col">Project</th>
				<th scope="col">Skills needed</th>
				<th scope="col" class="num">Budget</th>
				<th scope="col">Deadline</th>
				<th scope="col" class="num">Proposals</th>
				<th scope="col">Status</th>
			</tr>
		</thead>
		<tbody>
			{#each projects as project (project.project_id)}
				<tr>
					<td>
						<a href="/projects/{project.project_id}">{project.title}</a>
						<span class="cell-sub">{project.client_name}, {project.service_name}</span>
					</td>
					<td>
						<ul class="chips">
							{#each project.skills as skill}<li class="chip">{skill.skill_name}</li>{/each}
						</ul>
					</td>
					<td class="num">{money(project.budget)}</td>
					<td class="nowrap">{date(project.deadline)}</td>
					<td class="num">{project.proposal_count}</td>
					<td><Badge status={project.status} /></td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>
