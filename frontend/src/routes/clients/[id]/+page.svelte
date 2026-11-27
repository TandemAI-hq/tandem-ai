<script lang="ts">
	// A client's public profile.
	import { page } from '$app/state';
	import { api, errorMessage } from '#lib/api.ts';
	import RatingStars from '#lib/components/RatingStars.svelte';
	import ReviewList from '#lib/components/ReviewList.svelte';
	import { date, money } from '#lib/format.ts';
	import type { Review, Row } from '#lib/types.ts';

	interface Client {
		client_id: number;
		client_name: string;
		contact_name: string;
		organisation_name: string | null;
		client_type: string;
		country: string;
		member_since: string;
		avg_rating: number;
		summary: Row;
		reviews: Review[];
	}

	let client = $state<Client | null>(null);
	let error = $state('');

	$effect(() => {
		const id = page.params.id;
		client = null;
		api.get<Client>(`/clients/${id}`).then(
			(result) => (client = result),
			(caught) => (error = errorMessage(caught))
		);
	});
</script>

<svelte:head>
	<title>{client?.client_name ?? 'Client'} | Tandem AI</title>
</svelte:head>

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if !client}
	<p class="muted">Loading…</p>
{:else}
	<header class="head">
		<h1>{client.client_name}</h1>
		<div class="row">
			{#if client.avg_rating}<RatingStars value={client.avg_rating} showNumber />{:else}<span class="muted">No ratings yet</span>{/if}
			<span class="muted small">{client.client_type}{client.country ? ', ' + client.country : ''}</span>
		</div>
		{#if client.organisation_name}<p class="muted">Contact: {client.contact_name}</p>{/if}
	</header>

	<div class="split">
		<section class="panel panel-flush">
			<div class="panel-head"><h2>Reviews from freelancers</h2></div>
			<ReviewList reviews={client.reviews} />
		</section>

		<aside class="panel stack">
			<h2>At a glance</h2>
			<dl class="facts">
				<dt>Projects posted</dt>
				<dd>{client.summary.total_projects}</dd>
				<dt>Open</dt>
				<dd>{client.summary.open_projects}</dd>
				<dt>In progress</dt>
				<dd>{client.summary.in_progress_projects}</dd>
				<dt>Completed</dt>
				<dd>{client.summary.completed_projects}</dd>
				<dt>Cancelled</dt>
				<dd>{client.summary.cancelled_projects}</dd>
				<dt>Total paid to freelancers</dt>
				<dd>{money(client.summary.total_spent)}</dd>
				<dt>Member since</dt>
				<dd>{date(client.member_since)}</dd>
			</dl>
			<p class="source-note">Figures from <code>vw_client_project_summary</code></p>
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
</style>
