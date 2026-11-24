<script lang="ts">
	// Every proposal this freelancer has sent.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import Confirm from '#lib/components/Confirm.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import { date, money } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Row } from '#lib/types.ts';

	let proposals = $state<Row[] | null>(null);
	let error = $state('');
	let withdrawing = $state<Row | null>(null);

	async function load() {
		try {
			proposals = await api.get<Row[]>('/proposals/mine');
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	async function withdraw() {
		if (!withdrawing) return;
		try {
			await api.post(`/proposals/${withdrawing.proposal_id}/withdraw`);
			toast.success('Proposal withdrawn.');
		} catch (caught) {
			toast.error(errorMessage(caught));
		}
		withdrawing = null;
		await load();
	}

	onMount(load);
</script>

<PageHeader title="My proposals" description="Proposals you have sent, newest first.">
	{#snippet actions()}
		<Button variant="primary" href="/projects">Find projects</Button>
	{/snippet}
</PageHeader>

{#if error}
	<p class="form-error" role="alert">{error}</p>
{:else if proposals === null}
	<p class="muted">Loading…</p>
{:else}
	<section class="panel panel-flush">
		{#if proposals.length === 0}
			<EmptyState title="You have not sent a proposal yet" text="Browse open projects and bid on the ones that suit your skills.">
				<Button variant="primary" href="/projects">Find projects</Button>
			</EmptyState>
		{:else}
			<div class="table-wrap">
				<table>
					<thead>
						<tr>
							<th scope="col">Project</th>
							<th scope="col" class="num">Your price</th>
							<th scope="col" class="num">Days</th>
							<th scope="col">Sent</th>
							<th scope="col">Proposal</th>
							<th scope="col">Project</th>
							<th scope="col"><span class="visually-hidden">Actions</span></th>
						</tr>
					</thead>
					<tbody>
						{#each proposals as proposal (proposal.proposal_id)}
							<tr>
								<td>
									<a href="/projects/{proposal.project_id}">{proposal.title}</a>
									<span class="cell-sub">{proposal.client_name}, budget {money(proposal.budget)}</span>
								</td>
								<td class="num">{money(proposal.bid_amount)}</td>
								<td class="num">{proposal.estimated_days}</td>
								<td>{date(proposal.submitted_at)}</td>
								<td><Badge status={proposal.status} /></td>
								<td><Badge status={proposal.project_status} /></td>
								<td>
									{#if proposal.status === 'Pending'}
										<Button variant="danger" small onclick={() => (withdrawing = proposal)}>Withdraw</Button>
									{/if}
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
	</section>
{/if}

<Confirm
	bind:open={() => withdrawing !== null, (open) => { if (!open) withdrawing = null; }}
	title="Withdraw your proposal?"
	message="The client will no longer be able to accept it, and you cannot send another proposal for this project."
	confirmLabel="Withdraw proposal"
	cancelLabel="Keep proposal"
	onconfirm={withdraw}
/>

