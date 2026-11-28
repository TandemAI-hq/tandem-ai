<script lang="ts">
	// Everything about one project. What you can do here depends on who you
	// are (the client who posted it, a freelancer, or an administrator) and
	// on the project's status.
	import { page } from '$app/state';
	import { api, errorMessage } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import Confirm from '#lib/components/Confirm.svelte';
	import DisputeForm from '#lib/components/DisputeForm.svelte';
	import EmptyState from '#lib/components/EmptyState.svelte';
	import LifecycleRail from '#lib/components/LifecycleRail.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import PaymentForm from '#lib/components/PaymentForm.svelte';
	import PaymentMeter from '#lib/components/PaymentMeter.svelte';
	import ProposalForm from '#lib/components/ProposalForm.svelte';
	import RatingStars from '#lib/components/RatingStars.svelte';
	import ReviewForm from '#lib/components/ReviewForm.svelte';
	import { date, money } from '#lib/format.ts';
	import { session } from '#lib/session.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Match, ProjectDetail, Proposal } from '#lib/types.ts';

	let projectId = $derived(Number(page.params.id));

	let project = $state<ProjectDetail | null>(null);
	let proposals = $state<Proposal[]>([]);
	let matches = $state<Match[]>([]);
	let error = $state('');
	let aiEnabled = $state(false);
	let explanations = $state<Record<number, string>>({});
	let explaining = $state<number | null>(null);

	// Which dialog is open, if any.
	let dialog = $state<'payment' | 'review' | 'dispute' | null>(null);
	let confirming = $state<'cancel' | 'complete' | 'withdraw' | null>(null);
	let acceptTarget = $state<Proposal | null>(null);

	let isAdmin = $derived(session.is('admin'));
	let isOwner = $derived(project?.viewer.is_owner ?? false);
	let isAssigned = $derived(project?.viewer.is_assigned_freelancer ?? false);
	let canManage = $derived(isOwner || isAdmin);

	// The payment figures, present only when this viewer is allowed to see them.
	let payment = $derived.by(() => {
		const a = project?.assignment;
		if (!a || a.agreed_amount === undefined) return null;
		return {
			agreed: a.agreed_amount,
			fee: a.platform_fee ?? 0,
			paid: a.amount_paid ?? 0,
			outstanding: a.outstanding_amount ?? 0,
			status: a.payment_status ?? ''
		};
	});

	// The review this viewer has already written, if there is one.
	let myDirection = $derived(isOwner ? 'ClientToFreelancer' : 'FreelancerToClient');
	let hasReviewed = $derived(project?.reviews.some((review) => review.direction === myDirection) ?? false);
	let canReview = $derived((isOwner || isAssigned) && project?.status === 'Completed' && !hasReviewed);
	let canPay = $derived(
		isOwner &&
			payment !== null &&
			payment.outstanding > 0 &&
			(project?.status === 'In Progress' || project?.status === 'Completed')
	);
	let canComplete = $derived(canManage && project?.status === 'In Progress');
	let canCancel = $derived(
		(isOwner && project?.status === 'Open') || (isAdmin && (project?.status === 'Open' || project?.status === 'In Progress'))
	);

	async function load() {
		error = '';
		try {
			project = await api.get<ProjectDetail>(`/projects/${projectId}`);
			if (project.viewer.is_owner || session.is('admin')) {
				proposals = await api.get<Proposal[]>(`/projects/${projectId}/proposals`);
				matches = project.status === 'Open' ? await api.get<Match[]>(`/projects/${projectId}/matches`) : [];
			}
		} catch (caught) {
			error = errorMessage(caught);
		}
	}

	// Load when the page opens and again whenever the id in the address changes.
	$effect(() => {
		projectId;
		project = null;
		proposals = [];
		matches = [];
		explanations = {};
		load();
	});

	$effect(() => {
		api.get<{ enabled: boolean }>('/ai/status').then((status) => (aiEnabled = status.enabled)).catch(() => {});
	});

	/** Run an action, show the result, then refresh the page's data. */
	async function act(action: () => Promise<unknown>, success: string) {
		try {
			await action();
			toast.success(success);
		} catch (caught) {
			toast.error(errorMessage(caught));
		}
		await load();
	}

	const accept = (proposal: Proposal) =>
		act(() => api.post(`/proposals/${proposal.proposal_id}/accept`), `${proposal.freelancer_name} is now assigned to this project.`);
	const complete = () => act(() => api.post(`/projects/${projectId}/complete`), 'Project marked as completed.');
	const cancel = () => act(() => api.post(`/projects/${projectId}/cancel`), 'Project cancelled.');
	const withdraw = () =>
		act(() => api.post(`/proposals/${project?.my_proposal?.proposal_id}/withdraw`), 'Proposal withdrawn.');

	function closeAndReload() {
		dialog = null;
		load();
	}

	async function explain(match: Match) {
		explaining = match.freelancer_id;
		try {
			const result = await api.post<{ explanation: string }>('/ai/explain-match', {
				project_id: projectId,
				freelancer_id: match.freelancer_id
			});
			explanations[match.freelancer_id] = result.explanation;
		} catch (caught) {
			toast.error(errorMessage(caught));
		} finally {
			explaining = null;
		}
	}

	const reviewHeading: Record<string, string> = {
		ClientToFreelancer: 'The client reviewed the freelancer',
		FreelancerToClient: 'The freelancer reviewed the client'
	};
</script>

<svelte:head>
	<title>{project?.title ?? 'Project'} | Tandem AI</title>
</svelte:head>

{#if error}
	<p class="form-error" role="alert">{error}</p>
	<p><a href="/projects">Back to projects</a></p>
{:else if !project}
	<p class="muted">Loading…</p>
{:else}
	<header class="head">
		<div class="row">
			<Badge status={project.status} />
			<span class="muted small">{project.category_name}, {project.service_name}</span>
		</div>
		<h1>{project.title}</h1>
		<p class="muted">
			Posted by <a href="/clients/{project.client.client_id}">{project.client.client_name}</a>
			on {date(project.posted_date)}
		</p>
	</header>

	<div class="split">
		<div class="stack-lg">
			<section class="panel">
				<LifecycleRail
					status={project.status}
					posted={project.posted_date}
					assigned={project.assignment?.start_date}
					completed={project.completed_date}
				/>
			</section>

			<section class="panel stack">
				<h2>What the client needs</h2>
				<p class="prose">{project.description}</p>
				<div>
					<h3>Skills required</h3>
					<ul class="chips skills">
						{#each project.skills as skill}<li class="chip">{skill.skill_name}</li>{/each}
					</ul>
				</div>
			</section>

			<!-- Freelancers: send a proposal, or see the one already sent. -->
			{#if session.is('freelancer')}
				<section class="panel stack">
					{#if project.my_proposal}
						<div class="row-between">
							<h2>Your proposal</h2>
							<Badge status={project.my_proposal.status} />
						</div>
						<dl class="facts">
							<dt>Your price</dt>
							<dd>{money(project.my_proposal.bid_amount)}</dd>
							<dt>Days you need</dt>
							<dd>{project.my_proposal.estimated_days}</dd>
							<dt>Sent</dt>
							<dd>{date(project.my_proposal.submitted_at)}</dd>
						</dl>
						<p class="prose">{project.my_proposal.cover_letter}</p>
						{#if project.my_proposal.status === 'Pending'}
							<div><Button variant="danger" onclick={() => (confirming = 'withdraw')}>Withdraw proposal</Button></div>
						{/if}
					{:else if project.status === 'Open'}
						<h2>Send a proposal</h2>
						<ProposalForm {projectId} budget={project.budget} onsubmitted={load} />
					{:else}
						<h2>Proposals are closed</h2>
						<p class="muted">This project is {project.status.toLowerCase()}, so it is no longer taking proposals.</p>
					{/if}
				</section>
			{/if}

			<!-- The client and administrators: compare proposals. -->
			{#if canManage}
				<section class="panel panel-flush">
					<div class="panel-head">
						<h2>Proposals</h2>
						<span class="muted small">{proposals.length} received</span>
					</div>
					{#if proposals.length === 0}
						<EmptyState title="No proposals yet" text="Freelancers can send proposals while the project is open." />
					{:else}
						<ul class="proposals">
							{#each proposals as proposal (proposal.proposal_id)}
								<li>
									<div class="row-between">
										<div>
											<a class="person" href="/freelancers/{proposal.freelancer_id}">{proposal.freelancer_name}</a>
											<span class="cell-sub">{proposal.headline}</span>
										</div>
										<Badge status={proposal.status} />
									</div>
									<div class="row bid">
										<span><strong>{money(proposal.bid_amount)}</strong></span>
										<span>{proposal.estimated_days} days</span>
										{#if proposal.avg_rating}<RatingStars value={proposal.avg_rating} showNumber />{:else}<span class="muted">No ratings yet</span>{/if}
										<span class="muted">{proposal.projects_completed} completed</span>
									</div>
									<p class="prose small">{proposal.cover_letter}</p>
									{#if isOwner && project.status === 'Open' && proposal.status === 'Pending'}
										<div><Button variant="primary" small onclick={() => (acceptTarget = proposal)}>Accept this proposal</Button></div>
									{/if}
								</li>
							{/each}
						</ul>
					{/if}
				</section>
			{/if}

			{#if canManage && project.status === 'Open'}
				<section class="panel panel-flush">
					<div class="panel-head">
						<h2>Freelancers with the right skills</h2>
						<span class="source-note">From <code>sp_find_freelancers_by_skills</code></span>
					</div>
					{#if matches.length === 0}
						<EmptyState title="No freelancer has these skills yet" />
					{:else}
						<div class="table-wrap">
							<table>
								<thead>
									<tr>
										<th scope="col">Freelancer</th>
										<th scope="col">Skills matched</th>
										<th scope="col">Rating</th>
										<th scope="col" class="num">Hourly rate</th>
										<th scope="col">Proposal</th>
									</tr>
								</thead>
								<tbody>
									{#each matches as match (match.freelancer_id)}
										<tr>
											<td>
												<a href="/freelancers/{match.freelancer_id}">{match.full_name}</a>
												<span class="cell-sub">{match.headline}</span>
												{#if explanations[match.freelancer_id]}
													<p class="explanation">{explanations[match.freelancer_id]}</p>
												{:else if aiEnabled}
													<Button variant="quiet" small loading={explaining === match.freelancer_id} onclick={() => explain(match)}>
														Explain this match
													</Button>
												{/if}
											</td>
											<td>{match.matched_skills} of {match.required_skills}</td>
											<td>{#if match.avg_rating}<RatingStars value={match.avg_rating} showNumber />{:else}<span class="muted">None yet</span>{/if}</td>
											<td class="num">{money(match.hourly_rate)}</td>
											<td>{match.has_proposed ? 'Sent' : 'Not yet'}</td>
										</tr>
									{/each}
								</tbody>
							</table>
						</div>
					{/if}
				</section>
			{/if}

			{#if project.reviews.length > 0 || canReview}
				<section class="panel stack">
					<h2>Reviews</h2>
					{#each project.reviews as review (review.review_id)}
						<div>
							<h3>{reviewHeading[review.direction ?? '']}</h3>
							<RatingStars value={review.rating} showNumber />
							{#if review.comment}<p class="prose">{review.comment}</p>{/if}
						</div>
					{/each}
					{#if canReview}
						<div><Button variant="primary" onclick={() => (dialog = 'review')}>Leave a review</Button></div>
					{/if}
				</section>
			{/if}
		</div>

		<aside class="stack">
			<section class="panel stack">
				<h2>Details</h2>
				<dl class="facts">
					<dt>Budget</dt>
					<dd>{money(project.budget)}</dd>
					<dt>Deadline</dt>
					<dd>{date(project.deadline)}</dd>
					<dt>Proposals</dt>
					<dd>{project.proposal_count}</dd>
					<dt>Client type</dt>
					<dd>{project.client.client_type}</dd>
					<dt>Client country</dt>
					<dd>{project.client.country || 'Not given'}</dd>
				</dl>
			</section>

			{#if project.assignment && payment}
				<section class="panel stack">
					<div class="row-between">
						<h2>Payment</h2>
						<Badge status={payment.status} />
					</div>
					<p class="small">
						Assigned to <a href="/freelancers/{project.assignment.freelancer_id}">{project.assignment.freelancer_name}</a>
					</p>
					<PaymentMeter agreed={payment.agreed} paid={payment.paid} />
					<dl class="facts">
						<dt>Agreed amount</dt>
						<dd>{money(payment.agreed)}</dd>
						<dt>Platform fee (10%)</dt>
						<dd>{money(payment.fee)}</dd>
						<dt>Started</dt>
						<dd>{date(project.assignment.start_date)}</dd>
						{#if project.assignment.end_date}
							<dt>Ended</dt>
							<dd>{date(project.assignment.end_date)}</dd>
						{/if}
					</dl>
					{#if canPay}
						<Button variant="primary" onclick={() => (dialog = 'payment')}>Record a payment</Button>
					{/if}
				</section>
			{:else if project.assignment}
				<!-- Someone outside the project: they see who is assigned, not the money. -->
				<section class="panel stack">
					<h2>Assigned freelancer</h2>
					<p class="small">
						<a href="/freelancers/{project.assignment.freelancer_id}">{project.assignment.freelancer_name}</a>,
						since {date(project.assignment.start_date)}
					</p>
				</section>
			{/if}

			{#if canComplete || canCancel || isOwner || isAssigned}
				<section class="panel stack">
					<h2>Actions</h2>
					{#if canComplete}
						<Button variant="primary" onclick={() => (confirming = 'complete')}>Mark as completed</Button>
					{/if}
					{#if (isOwner || isAssigned) && project.assignment}
						<Button onclick={() => (dialog = 'dispute')}>Raise a dispute</Button>
					{/if}
					{#if canCancel}
						<Button variant="danger" onclick={() => (confirming = 'cancel')}>Cancel project</Button>
					{/if}
					{#if isOwner && project.status === 'In Progress'}
						<p class="hint">Once a freelancer is assigned, only an administrator can cancel the project. Raise a dispute to ask.</p>
					{/if}
					{#if isOwner && project.status === 'Open' && proposals.length === 0}
						<p class="hint">Waiting for proposals. You can cancel the project while it is open.</p>
					{/if}
				</section>
			{/if}
		</aside>
	</div>

	<!-- Dialogs -->
	<Modal title="Record a payment" bind:open={() => dialog === 'payment', (open) => { if (!open) dialog = null; }}>
		{#if project.assignment && payment}
			<PaymentForm assignmentId={project.assignment.assignment_id} outstanding={payment.outstanding} onpaid={closeAndReload} />
		{/if}
	</Modal>

	<Modal title="Leave a review" bind:open={() => dialog === 'review', (open) => { if (!open) dialog = null; }}>
		<ReviewForm {projectId} subject={isOwner ? (project.assignment?.freelancer_name ?? 'the freelancer') : project.client.client_name} onsaved={closeAndReload} />
	</Modal>

	<Modal title="Raise a dispute" bind:open={() => dialog === 'dispute', (open) => { if (!open) dialog = null; }}>
		<DisputeForm {projectId} onraised={closeAndReload} />
	</Modal>

	<Confirm
		bind:open={() => confirming === 'cancel', (open) => { if (!open) confirming = null; }}
		title="Cancel this project?"
		message={project.status === 'In Progress'
			? 'The project will stop. Payments already made stay as they are; there are no refunds. This cannot be undone.'
			: 'Any pending proposals will be rejected. This cannot be undone.'}
		confirmLabel="Cancel project"
		cancelLabel="Keep project"
		onconfirm={cancel}
	/>
	<Confirm
		bind:open={() => confirming === 'withdraw', (open) => { if (!open) confirming = null; }}
		title="Withdraw your proposal?"
		message="The client will no longer be able to accept it, and you cannot send another proposal for this project."
		confirmLabel="Withdraw proposal"
		cancelLabel="Keep proposal"
		onconfirm={withdraw}
	/>
	<Modal title="Mark as completed?" bind:open={() => confirming === 'complete', (open) => { if (!open) confirming = null; }}>
		<p>
			This confirms the work is finished. Both sides can then leave a review.
			{#if payment && payment.outstanding > 0}
				{money(payment.outstanding)} is still outstanding and can be paid afterwards.
			{/if}
		</p>
		<div class="row dialog-actions">
			<Button variant="primary" onclick={() => { confirming = null; complete(); }}>Mark as completed</Button>
			<Button onclick={() => (confirming = null)}>Not yet</Button>
		</div>
	</Modal>
	<Modal title="Accept this proposal?" bind:open={() => acceptTarget !== null, (open) => { if (!open) acceptTarget = null; }}>
		{#if acceptTarget}
			<p>
				{acceptTarget.freelancer_name} will be assigned for {money(acceptTarget.bid_amount)}.
				The project moves to In Progress and every other pending proposal is rejected.
			</p>
			<div class="row dialog-actions">
				<Button variant="primary" onclick={() => { const chosen = acceptTarget; acceptTarget = null; if (chosen) accept(chosen); }}>
					Accept proposal
				</Button>
				<Button onclick={() => (acceptTarget = null)}>Keep comparing</Button>
			</div>
		{/if}
	</Modal>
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
		max-width: 26ch;
	}
	.skills {
		margin-top: var(--space-2);
	}
	.proposals {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.proposals li {
		padding: var(--space-4) var(--space-5);
		border-bottom: 1px solid var(--md-sys-color-outline-variant);
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
	}
	.proposals li:last-child {
		border-bottom: none;
	}
	.person {
		font-weight: 500;
	}
	.bid {
		font-size: 0.875rem;
		gap: var(--space-4);
		font-variant-numeric: tabular-nums;
	}
	.explanation {
		margin-top: var(--space-2);
		font-size: 0.875rem;
		color: var(--md-sys-color-on-surface-variant);
		max-width: 52ch;
	}
	.dialog-actions {
		margin-top: var(--space-5);
	}
	aside :global(.button) {
		width: 100%;
	}
</style>
