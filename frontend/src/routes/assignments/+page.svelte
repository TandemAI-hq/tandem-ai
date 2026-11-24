<script lang="ts">
	// Projects this freelancer has been assigned to, with what has been paid.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import PaymentMeter from '#lib/components/PaymentMeter.svelte';
	import { date, money } from '#lib/format.ts';
	import type { Row } from '#lib/types.ts';

	let assignments = $state<Row[] | null>(null);
	let error = $state('');

	onMount(async () => {
		try {
			assignments = await api.get<Row[]>('/assignments/mine');
		} catch (caught) {
			error = errorMessage(caught);
		}
	});
</script>

<PageHeader title="My work" description="Projects where a client accepted your proposal." />

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if assignments === null}
	<p class="muted">Loading…</p>
{:else if assignments.length === 0}
	<section class="panel">
		<EmptyState title="No assigned projects yet" text="When a client accepts one of your proposals, the project appears here.">
			<Button variant="primary" href="/projects">Find projects</Button>
		</EmptyState>
	</section>
{:else}
	<ul class="work">
		{#each assignments as assignment (assignment.assignment_id)}
			<li class="panel">
				<div class="row-between">
					<div>
						<a class="title" href="/projects/{assignment.project_id}">{assignment.title}</a>
						<p class="muted small">
							{assignment.client_name}, started {date(assignment.start_date)}{assignment.end_date ? ', ended ' + date(assignment.end_date) : ''}
						</p>
					</div>
					<div class="row">
						<Badge status={assignment.project_status} />
						<Badge status={assignment.payment_status} />
					</div>
				</div>
				<PaymentMeter agreed={assignment.agreed_amount} paid={assignment.amount_paid} />
				<p class="small muted">
					Agreed {money(assignment.agreed_amount)}. After the 10% platform fee you keep
					{money(assignment.agreed_amount - assignment.platform_fee)}.
				</p>
			</li>
		{/each}
	</ul>
{/if}

<style>
	.work {
		list-style: none;
		margin: 0;
		padding: 0;
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}
	.work li {
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
	}
	.title {
		font-family: var(--md-ref-typeface-brand);
		font-size: 1.375rem;
		font-weight: 500;
		text-decoration: none;
		color: var(--md-sys-color-on-surface);
	}
	.title:hover {
		color: var(--md-sys-color-primary);
		text-decoration: underline;
	}
</style>
