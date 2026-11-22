<script lang="ts">
	// The public landing page. It explains the platform by showing the thing
	// it manages: one project moving from posted to paid.
	import { onMount } from 'svelte';
	import { api } from '#lib/api.ts';
	import Badge from '#lib/components/Badge.svelte';
	import Button from '#lib/components/Button.svelte';
	import LifecycleRail from '#lib/components/LifecycleRail.svelte';
	import PaymentMeter from '#lib/components/PaymentMeter.svelte';
	import { session } from '#lib/session.svelte.ts';
	import type { Category } from '#lib/types.ts';

	let categories = $state<Category[]>([]);

	onMount(async () => {
		categories = await api.get<Category[]>('/categories').catch(() => []);
	});
</script>

<svelte:head>
	<title>Tandem AI: hire freelance AI engineers, or find AI work</title>
</svelte:head>

<div class="landing">
	<section class="hero">
		<div class="pitch">
			<h1 class="display">Post an AI project. Choose a proposal. Pay as the work lands.</h1>
			<p class="lede">
				Tandem AI connects organisations that need machine learning, language and vision work with
				freelancers who do it. Every project follows the same clear path, so both sides always know
				what happens next and what has been paid.
			</p>
			<div class="row">
				{#if session.user}
					<Button variant="primary" href="/dashboard">Go to your dashboard</Button>
				{:else}
					<Button variant="primary" href="/register">Create an account</Button>
					<Button href="/login">Log in</Button>
				{/if}
			</div>
		</div>

		<!-- A real project from the sample data, shown the way the app shows it. -->
		<figure class="specimen">
			<div class="row-between">
				<div>
					<p class="specimen-title">Credit risk scoring model</p>
					<p class="muted small">FinEdge Analytics, with Nimal Perera</p>
				</div>
				<Badge status="Completed" />
			</div>
			<LifecycleRail status="Completed" posted="2026-07-01" assigned="2026-07-08" completed="2026-10-28" />
			<PaymentMeter agreed={4000} paid={4000} />
			<figcaption class="muted small">One of the sample projects, shown as it appears inside the app.</figcaption>
		</figure>
	</section>

	<section class="two">
		<div>
			<h2>If you need AI work done</h2>
			<ol class="steps">
				<li><strong>Post a project.</strong> Describe the work, set a budget and deadline, and pick the skills it needs.</li>
				<li><strong>Compare proposals.</strong> Freelancers bid with a price and a timescale. You also see who matches your required skills.</li>
				<li><strong>Select and pay.</strong> Accept one proposal, pay in instalments, and mark the project complete when you are happy.</li>
			</ol>
		</div>
		<div>
			<h2>If you do AI work</h2>
			<ol class="steps">
				<li><strong>Build your profile.</strong> List your skills, your level in each, and the services you offer with your prices.</li>
				<li><strong>Send proposals.</strong> Browse open projects by area or skill and bid on the ones that suit you.</li>
				<li><strong>Deliver and get paid.</strong> Track what has been paid on each project, then exchange reviews when it is done.</li>
			</ol>
		</div>
	</section>

	{#if categories.length > 0}
		<section>
			<h2>Areas of work</h2>
			<ul class="areas">
				{#each categories as category}
					<li>
						<p class="area-name">{category.category_name}</p>
						<p class="muted small">{category.description}</p>
						<p class="small counts">{category.skill_count} skills, {category.service_count} services</p>
					</li>
				{/each}
			</ul>
		</section>
	{/if}
</div>

<style>
	.landing {
		max-width: 72rem;
		margin: 0 auto;
		padding: var(--space-6) clamp(1rem, 4vw, 3rem) var(--space-7);
		display: flex;
		flex-direction: column;
		gap: var(--space-7);
	}
	.hero {
		display: grid;
		grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
		gap: var(--space-7);
		align-items: center;
	}
	.lede {
		font-size: 1.125rem;
		color: var(--md-sys-color-on-surface-variant);
		max-width: 52ch;
		margin: var(--space-5) 0;
	}
	.specimen {
		margin: 0;
		background: var(--md-sys-color-surface-container-low);
		border-radius: var(--shape-xl);
		padding: var(--space-6);
		display: flex;
		flex-direction: column;
		gap: var(--space-5);
	}
	.specimen-title {
		font-size: 1.375rem;
		line-height: 1.75rem;
	}
	.two {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(18rem, 1fr));
		gap: var(--space-7);
	}
	.steps {
		margin: var(--space-4) 0 0;
		padding-left: 1.3rem;
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
		color: var(--md-sys-color-on-surface-variant);
		max-width: 46ch;
	}
	.steps strong {
		color: var(--md-sys-color-on-surface);
	}
	.steps li::marker {
		font-weight: 500;
		color: var(--md-sys-color-on-surface);
	}
	.areas {
		list-style: none;
		margin: var(--space-4) 0 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
		border-top: 1px solid var(--md-sys-color-outline);
	}
	.areas li {
		padding: var(--space-4) var(--space-4) var(--space-4) 0;
		border-bottom: 1px solid var(--md-sys-color-outline-variant);
	}
	.area-name {
		font-weight: 500;
	}
	.counts {
		margin-top: var(--space-2);
		color: var(--md-sys-color-on-surface-variant);
	}
	@media (max-width: 56rem) {
		.hero {
			grid-template-columns: minmax(0, 1fr);
			gap: var(--space-6);
		}
	}
</style>
