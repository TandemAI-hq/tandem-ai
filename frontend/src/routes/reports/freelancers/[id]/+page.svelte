<script lang="ts">
	// The full report on one freelancer, from sp_freelancer_report.
	import { page } from '$app/state';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import DataTable from '#lib/components/DataTable.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import type { Row } from '#lib/types.ts';

	interface Report {
		freelancer: Row;
		summary: Row;
		skills: Row[];
		services: Row[];
		assignments: Row[];
		reviews: Row[];
	}

	let report = $state<Report | null>(null);
	let error = $state('');

	$effect(() => {
		const id = page.params.id;
		report = null;
		api.get<Report>(`/reports/freelancers/${id}`).then(
			(result) => (report = result),
			(caught) => (error = errorMessage(caught))
		);
	});
</script>

{#if error}
	<p class="form-error" role="alert">{error}</p>
	<p><a href="/reports/freelancers">Back to the freelancer report</a></p>
{:else if !report}
	<p class="muted">Loading…</p>
{:else}
	<PageHeader title={report.freelancer.full_name} description={report.freelancer.headline} />
	<div class="stack-lg">
		<div class="row">
			<Badge status={report.freelancer.is_active ? 'Active' : 'Deactivated'} />
			<span class="muted small">{report.freelancer.email}, {report.freelancer.country}</span>
			<span class="source-note">From <code>sp_freelancer_report</code></span>
		</div>

		<div class="tiles">
			<StatTile stat={{ label: 'Proposals sent', value: report.summary.proposals_sent, kind: 'number' }} />
			<StatTile stat={{ label: 'Projects won', value: report.summary.projects_won, kind: 'number' }} />
			<StatTile stat={{ label: 'Projects completed', value: report.summary.projects_completed, kind: 'number' }} />
			<StatTile stat={{ label: 'Earned after fee', value: report.summary.total_earned, kind: 'money' }} />
			<StatTile stat={{ label: 'Average rating', value: report.summary.avg_rating, kind: 'rating' }} />
		</div>

		<section class="panel panel-flush">
			<div class="panel-head"><h2>Assigned projects</h2></div>
			<DataTable
				rows={report.assignments}
				emptyTitle="No assigned projects"
				columns={[
					{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}`, sub: (row: Row) => row.client_name },
					{ key: 'project_status', label: 'Project', kind: 'status' },
					{ key: 'agreed_amount', label: 'Agreed', kind: 'money' },
					{ key: 'amount_paid', label: 'Paid', kind: 'money' },
					{ key: 'outstanding_amount', label: 'Outstanding', kind: 'money' },
					{ key: 'payment_status', label: 'Payment', kind: 'status' }
				]}
			/>
		</section>

		<div class="grid-2">
			<section class="panel panel-flush">
				<div class="panel-head"><h2>Skills</h2></div>
				<DataTable
					rows={report.skills}
					emptyTitle="No skills listed"
					columns={[
						{ key: 'skill_name', label: 'Skill', sub: (row: Row) => row.category_name },
						{ key: 'proficiency', label: 'Level' }
					]}
				/>
			</section>
			<section class="panel panel-flush">
				<div class="panel-head"><h2>Services</h2></div>
				<DataTable
					rows={report.services}
					emptyTitle="No services listed"
					columns={[
						{ key: 'service_name', label: 'Service' },
						{ key: 'price', label: 'Price from', kind: 'money' }
					]}
				/>
			</section>
		</div>

		<section class="panel panel-flush">
			<div class="panel-head"><h2>Reviews from clients</h2></div>
			<DataTable
				rows={report.reviews}
				emptyTitle="No reviews yet"
				columns={[
					{ key: 'title', label: 'Project', href: (row: Row) => `/projects/${row.project_id}` },
					{ key: 'rating', label: 'Rating', kind: 'rating' },
					{ key: 'comment', label: 'Comment' },
					{ key: 'created_at', label: 'Date', kind: 'date' }
				]}
			/>
		</section>
	</div>
{/if}

