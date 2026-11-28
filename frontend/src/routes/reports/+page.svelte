<script lang="ts">
	// The reports landing page for managers and administrators.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import BarChart from '#lib/components/BarChart.svelte';
	import Button from '#lib/components/Button.svelte';
	import ColumnChart from '#lib/components/ColumnChart.svelte';
	import DataTable from '#lib/components/DataTable.svelte';
	import Field from '#lib/components/Field.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import { money, month } from '#lib/format.ts';
	import type { Row, Stat } from '#lib/types.ts';

	interface Overview {
		stats: Stat[];
		projects_by_status: { status: string; count: number }[];
		proposals_by_status: { status: string; count: number }[];
		projects_by_category: { category_name: string; count: number; total_budget: number }[];
		top_freelancers: Row[];
	}

	interface RevenueReport {
		date_from: string;
		date_to: string;
		payment_count: number;
		total_payments: number;
		platform_revenue: number;
		by_month: { month: string; total_payments: number; platform_revenue: number }[];
	}

	let overview = $state<Overview | null>(null);
	let monthly = $state<Row[]>([]);
	let error = $state('');

	// The date-range revenue report (sp_revenue_report).
	let dateFrom = $state('2026-09-01');
	let dateTo = $state('2026-10-31');
	let revenue = $state<RevenueReport | null>(null);
	let revenueError = $state('');
	let running = $state(false);

	// Show statuses in the order a project moves through them.
	const statusOrder = ['Open', 'In Progress', 'Completed', 'Cancelled'];
	let byStatus = $derived(
		statusOrder.map((status) => ({
			label: status,
			value: overview?.projects_by_status.find((row) => row.status === status)?.count ?? 0
		}))
	);

	onMount(async () => {
		try {
			[overview, monthly] = await Promise.all([
				api.get<Overview>('/reports/overview'),
				api.get<Row[]>('/reports/monthly-revenue')
			]);
		} catch (caught) {
			error = errorMessage(caught);
		}
	});

	async function runRevenue(event?: SubmitEvent) {
		event?.preventDefault();
		revenueError = '';
		running = true;
		try {
			revenue = await api.get<RevenueReport>('/reports/revenue', { date_from: dateFrom, date_to: dateTo });
		} catch (caught) {
			revenue = null;
			revenueError = errorMessage(caught);
		} finally {
			running = false;
		}
	}
</script>

<PageHeader title="Reports" description="Activity and revenue across the whole platform. Each section says which database view or procedure it reads from." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if !overview}
	<p class="muted">Loading…</p>
{:else}
	<div class="stack-lg">
		<div class="tiles">
			{#each overview.stats as stat}<StatTile {stat} />{/each}
		</div>

		<section class="panel stack">
			<div class="row-between">
				<h2>Payments completed each month</h2>
				<span class="source-note">From <code>vw_monthly_revenue</code></span>
			</div>
			<div class="chart-and-table">
				<ColumnChart
					label="Payments completed each month"
					format={money}
					items={monthly.map((row) => ({
						label: month(row.revenue_month),
						value: row.total_payments,
						details: [`${row.payment_count} payments`, `${money(row.platform_revenue)} platform revenue`]
					}))}
				/>
				<DataTable
					rows={monthly}
					columns={[
						{ key: 'revenue_month', label: 'Month', kind: 'month' },
						{ key: 'payment_count', label: 'Payments', kind: 'number' },
						{ key: 'total_payments', label: 'Total paid', kind: 'money' },
						{ key: 'platform_revenue', label: 'Platform revenue', kind: 'money' }
					]}
				/>
			</div>
		</section>

		<div class="grid-2">
			<section class="panel stack">
				<h2>Projects by status</h2>
				<BarChart label="Projects by status" items={byStatus} />
			</section>
			<section class="panel stack">
				<h2>Projects by AI area</h2>
				<BarChart
					label="Projects by AI area"
					items={overview.projects_by_category.map((row) => ({
						label: row.category_name,
						value: row.count,
						detail: `Budgets total ${money(row.total_budget)}`
					}))}
				/>
			</section>
		</div>

		<section class="panel stack">
			<div class="row-between">
				<h2>Revenue between two dates</h2>
				<span class="source-note">From <code>sp_revenue_report</code></span>
			</div>
			<form class="filters" onsubmit={runRevenue}>
				<Field label="From" type="date" bind:value={dateFrom} required />
				<Field label="To" type="date" bind:value={dateTo} required />
				<div class="row"><Button variant="primary" type="submit" loading={running}>Run report</Button></div>
			</form>
			{#if revenueError}<p class="form-error" role="alert">{revenueError}</p>{/if}
			{#if revenue}
				<div class="tiles">
					<StatTile stat={{ label: 'Payments completed', value: revenue.payment_count, kind: 'number' }} />
					<StatTile stat={{ label: 'Total paid', value: revenue.total_payments, kind: 'money' }} />
					<StatTile stat={{ label: 'Platform revenue (10%)', value: revenue.platform_revenue, kind: 'money' }} />
				</div>
				<DataTable
					rows={revenue.by_month}
					emptyTitle="No completed payments in this period"
					columns={[
						{ key: 'month', label: 'Month', kind: 'month' },
						{ key: 'total_payments', label: 'Total paid', kind: 'money' },
						{ key: 'platform_revenue', label: 'Platform revenue', kind: 'money' }
					]}
				/>
			{/if}
		</section>

		<section class="panel panel-flush">
			<div class="panel-head">
				<h2>Highest earning freelancers</h2>
				<a class="small" href="/reports/freelancers">All freelancers</a>
			</div>
			<DataTable
				rows={overview.top_freelancers}
				columns={[
					{ key: 'full_name', label: 'Freelancer', href: (row: Row) => `/reports/freelancers/${row.freelancer_id}` },
					{ key: 'projects_completed', label: 'Completed', kind: 'number' },
					{ key: 'total_earned', label: 'Earned after fee', kind: 'money' },
					{ key: 'avg_rating', label: 'Rating', kind: 'rating' }
				]}
			/>
		</section>
	</div>
{/if}

<style>
	.chart-and-table {
		display: grid;
		grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
		gap: var(--space-6);
		align-items: start;
	}
	@media (max-width: 62rem) {
		.chart-and-table {
			grid-template-columns: minmax(0, 1fr);
		}
	}
</style>
