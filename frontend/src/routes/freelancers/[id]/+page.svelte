<script lang="ts">
	// A freelancer's public profile.
	import { page } from '$app/state';
	import { api, errorMessage } from '#lib/api.ts';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import RatingStars from '#lib/components/RatingStars.svelte';
	import ReviewList from '#lib/components/ReviewList.svelte';
	import { date, money } from '#lib/format.ts';
	import type { Review, Row } from '#lib/types.ts';

	interface Freelancer {
		freelancer_id: number;
		full_name: string;
		headline: string;
		bio: string;
		hourly_rate: number;
		country: string;
		experience_years: number;
		member_since: string;
		avg_rating: number;
		summary: Row;
		skills: { skill_id: number; skill_name: string; category_name: string; proficiency: string }[];
		services: { service_id: number; service_name: string; price: number }[];
		reviews: Review[];
	}

	let freelancer = $state<Freelancer | null>(null);
	let error = $state('');

	$effect(() => {
		const id = page.params.id;
		freelancer = null;
		api.get<Freelancer>(`/freelancers/${id}`).then(
			(result) => (freelancer = result),
			(caught) => (error = errorMessage(caught))
		);
	});
</script>

<svelte:head>
	<title>{freelancer?.full_name ?? 'Freelancer'} | Tandem AI</title>
</svelte:head>

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if !freelancer}
	<p class="muted">Loading…</p>
{:else}
	<header class="head">
		<h1>{freelancer.full_name}</h1>
		<p class="headline">{freelancer.headline}</p>
		<div class="row">
			{#if freelancer.avg_rating}<RatingStars value={freelancer.avg_rating} showNumber />{:else}<span class="muted">No ratings yet</span>{/if}
			<span class="muted small">{freelancer.country}</span>
		</div>
	</header>

	<div class="split">
		<div class="stack-lg">
			{#if freelancer.bio}
				<section class="panel stack">
					<h2>About</h2>
					<p class="prose">{freelancer.bio}</p>
				</section>
			{/if}

			<section class="panel panel-flush">
				<div class="panel-head"><h2>Skills</h2></div>
				{#if freelancer.skills.length === 0}
					<EmptyState title="No skills listed yet" />
				{:else}
					<div class="table-wrap">
						<table>
							<thead>
								<tr><th scope="col">Skill</th><th scope="col">AI area</th><th scope="col">Level</th></tr>
							</thead>
							<tbody>
								{#each freelancer.skills as skill}
									<tr>
										<td>{skill.skill_name}</td>
										<td>{skill.category_name}</td>
										<td>{skill.proficiency}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
				{/if}
			</section>

			<section class="panel panel-flush">
				<div class="panel-head"><h2>Services offered</h2></div>
				{#if freelancer.services.length === 0}
					<EmptyState title="No services listed yet" />
				{:else}
					<div class="table-wrap">
						<table>
							<thead>
								<tr><th scope="col">Service</th><th scope="col" class="num">Price from</th></tr>
							</thead>
							<tbody>
								{#each freelancer.services as service}
									<tr><td>{service.service_name}</td><td class="num">{money(service.price)}</td></tr>
								{/each}
							</tbody>
						</table>
					</div>
				{/if}
			</section>

			<section class="panel panel-flush">
				<div class="panel-head"><h2>Reviews from clients</h2></div>
				<ReviewList reviews={freelancer.reviews} />
			</section>
		</div>

		<aside class="panel stack">
			<h2>At a glance</h2>
			<dl class="facts">
				<dt>Hourly rate</dt>
				<dd>{money(freelancer.hourly_rate)}</dd>
				<dt>Experience</dt>
				<dd>{freelancer.experience_years} years</dd>
				<dt>Projects won</dt>
				<dd>{freelancer.summary.projects_won}</dd>
				<dt>Projects completed</dt>
				<dd>{freelancer.summary.projects_completed}</dd>
				<dt>Proposals sent</dt>
				<dd>{freelancer.summary.proposals_sent}</dd>
				<dt>Member since</dt>
				<dd>{date(freelancer.member_since)}</dd>
			</dl>
			<p class="source-note">Figures from <code>vw_freelancer_project_summary</code></p>
		</aside>
	</div>
{/if}

<style>
	.head {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		margin-bottom: var(--space-5);
	}
	.head h1 {
		font-size: 2rem;
	}
	.headline {
		font-size: 1.375rem;
		color: var(--md-sys-color-on-surface-variant);
	}
</style>
