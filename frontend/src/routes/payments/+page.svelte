<script lang="ts">
	// Payments made (clients) or received (freelancers), plus what is still owed.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import StatTile from '#lib/components/StatTile.svelte';
	import { date, money } from '#lib/format.ts';
	import { session } from '#lib/session.svelte.ts';
	import type { Row } from '#lib/types.ts';

	const isFreelancer = session.is('freelancer');

	let payments = $state<Row[] | null>(null);
	let assignments = $state<Row[]>([]);
	let error = $state('');

	onMount(async () => {
		try {
			[payments, assignments] = await Promise.all([api.get<Row[]>('/payments/mine'), api.get<Row[]>('/assignments/mine')]);
		} catch (caught) {
			error = errorMessage(caught);
		}
	});

	// Only completed payments count as money that has moved.
	let completed = $derived((payments ?? []).filter((payment) => payment.status === 'Completed'));
	let totalPaid = $derived(completed.reduce((sum, payment) => sum + payment.amount, 0));
	let totalNet = $derived(completed.reduce((sum, payment) => sum + payment.net_amount, 0));
	// Cancelled projects are left out: nothing more will be paid on them.
	let owed = $derived(assignments.filter((a) => a.outstanding_amount > 0 && a.project_status !== 'Cancelled'));
	let totalOwed = $derived(owed.reduce((sum, a) => sum + a.outstanding_amount, 0));
</script>

<PageHeader title="Payments" description={isFreelancer ? 'What clients have paid you, and what is still to come.' : 'What you have paid freelancers, and what is still outstanding.'} />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if payments === null}
	<p class="muted">Loading…</p>
{:else}
	<div class="stack-lg">
		<div class="tiles">
			<StatTile stat={{ label: isFreelancer ? 'Paid by clients' : 'Paid to freelancers', value: totalPaid, kind: 'money' }} />
			{#if isFreelancer}
				<StatTile stat={{ label: 'You keep, after the 10% fee', value: totalNet, kind: 'money' }} />
			{/if}
			<StatTile stat={{ label: isFreelancer ? 'Still to be paid to you' : 'Still to pay', value: totalOwed, kind: 'money' }} />
		</div>

		{#if owed.length > 0}
			<section class="panel panel-flush">
				<div class="panel-head">
					<h2>Outstanding</h2>
					<span class="source-note">From <code>vw_project_payment_summary</code></span>
				</div>
				<div class="table-wrap">
					<table>
						<thead>
							<tr>
								<th scope="col">Project</th>
								<th scope="col" class="num">Agreed</th>
								<th scope="col" class="num">Paid</th>
								<th scope="col" class="num">Outstanding</th>
								<th scope="col">Payment</th>
							</tr>
						</thead>
						<tbody>
							{#each owed as assignment (assignment.assignment_id)}
								<tr>
									<td>
										<a href="/projects/{assignment.project_id}">{assignment.title}</a>
										<span class="cell-sub">{isFreelancer ? assignment.client_name : assignment.freelancer_name}</span>
									</td>
									<td class="num">{money(assignment.agreed_amount)}</td>
									<td class="num">{money(assignment.amount_paid)}</td>
									<td class="num"><strong>{money(assignment.outstanding_amount)}</strong></td>
									<td><Badge status={assignment.payment_status} /></td>
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
				{#if !isFreelancer}
					<p class="muted small pad">Open a project to record a payment.</p>
				{/if}
			</section>
		{/if}

		<section class="panel panel-flush">
			<div class="panel-head"><h2>Payment history</h2></div>
			{#if payments.length === 0}
				<EmptyState title="No payments yet" text={isFreelancer ? 'Payments appear here when a client pays for assigned work.' : 'Payments appear here once you pay a freelancer.'} />
			{:else}
				<div class="table-wrap">
					<table>
						<thead>
							<tr>
								<th scope="col">Date</th>
								<th scope="col">Project</th>
								<th scope="col">Method</th>
								<th scope="col" class="num">Amount</th>
								{#if isFreelancer}<th scope="col" class="num">You keep</th>{/if}
								<th scope="col">Status</th>
							</tr>
						</thead>
						<tbody>
							{#each payments as payment (payment.payment_id)}
								<tr>
									<td>{date(payment.payment_date)}</td>
									<td>
										<a href="/projects/{payment.project_id}">{payment.title}</a>
										<span class="cell-sub">{payment.other_party}</span>
									</td>
									<td>{payment.method}</td>
									<td class="num">{money(payment.amount)}</td>
									{#if isFreelancer}
										<td class="num">{payment.status === 'Completed' ? money(payment.net_amount) : '–'}</td>
									{/if}
									<td><Badge status={payment.status} /></td>
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
			{/if}
		</section>
	</div>
{/if}

<style>
	.pad {
		padding: var(--space-3) var(--space-5);
	}
</style>
