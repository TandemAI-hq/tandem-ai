<script lang="ts">
	// Browse freelancers by skill or AI area.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Field from '#lib/components/Field.svelte';
	import Select from '#lib/components/Select.svelte';
	import RatingStars from '#lib/components/RatingStars.svelte';
	import { money } from '#lib/format.ts';
	import type { Category, FreelancerListItem, Skill } from '#lib/types.ts';

	let categories = $state<Category[]>([]);
	let skills = $state<Skill[]>([]);
	let freelancers = $state<FreelancerListItem[] | null>(null);
	let error = $state('');

	let q = $state('');
	let categoryId = $state('');
	let skillId = $state('');

	let skillOptions = $derived(categoryId ? skills.filter((skill) => skill.category_id === Number(categoryId)) : skills);

	async function load(event?: SubmitEvent) {
		event?.preventDefault();
		error = '';
		try {
			freelancers = await api.get<FreelancerListItem[]>('/freelancers', { q, category_id: categoryId, skill_id: skillId });
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	function clearFilters() {
		q = '';
		categoryId = '';
		skillId = '';
		load();
	}

	onMount(async () => {
		[categories, skills] = await Promise.all([api.get<Category[]>('/categories'), api.get<Skill[]>('/skills')]);
		load();
	});
</script>

<PageHeader title="Find freelancers" description="Freelancers are listed with the best rated first." />

<div class="stack">
	<form class="panel filters" onsubmit={load}>
		<div>
			<Field label="Name or headline" type="search" icon="search" bind:value={q} />
		</div>
		<div>
			<Select label="AI area" bind:value={categoryId} options={[{ value: '', label: 'Any area' }, ...categories.map((category) => ({ value: String(category.category_id), label: category.category_name }))]} onchange={() => { skillId = ''; load(); }} />
		</div>
		<div>
			<Select label="Skill" bind:value={skillId} options={[{ value: '', label: 'Any skill' }, ...skillOptions.map((skill) => ({ value: String(skill.skill_id), label: skill.skill_name }))]} onchange={() => load()} />
		</div>
		<div class="row">
			<Button variant="primary" type="submit">Search</Button>
			{#if q || categoryId || skillId}<Button variant="quiet" onclick={clearFilters}>Clear filters</Button>{/if}
		</div>
	</form>

	{#if error}<p class="form-error" role="alert">{error}</p>{/if}

	<section class="panel panel-flush">
		{#if freelancers === null}
			<p class="muted pad">Loading…</p>
		{:else if freelancers.length === 0}
			<EmptyState title="No freelancers match these filters">
				<Button onclick={clearFilters}>Clear filters</Button>
			</EmptyState>
		{:else}
			<div class="table-wrap">
				<table>
					<thead>
						<tr>
							<th scope="col">Freelancer</th>
							<th scope="col">Skills</th>
							<th scope="col">Rating</th>
							<th scope="col" class="num">Completed</th>
							<th scope="col" class="num">Hourly rate</th>
						</tr>
					</thead>
					<tbody>
						{#each freelancers as freelancer (freelancer.freelancer_id)}
							<tr>
								<td>
									<a href="/freelancers/{freelancer.freelancer_id}">{freelancer.full_name}</a>
									<span class="cell-sub">{freelancer.headline}</span>
									<span class="cell-sub">{freelancer.country}, {freelancer.experience_years} years of experience</span>
								</td>
								<td>
									<ul class="chips">
										{#each freelancer.skills as skill}<li class="chip">{skill}</li>{/each}
									</ul>
								</td>
								<td>
									{#if freelancer.avg_rating}<RatingStars value={freelancer.avg_rating} showNumber />{:else}<span class="muted">None yet</span>{/if}
								</td>
								<td class="num">{freelancer.projects_completed}</td>
								<td class="num">{money(freelancer.hourly_rate)}</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>
</div>

<style>
	.pad {
		padding: var(--space-5);
	}
</style>
