<script lang="ts">
	// A client posts a new project. The API passes this to sp_register_project,
	// which saves the project and its required skills together.
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import Field from '#lib/components/Field.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Select from '#lib/components/Select.svelte';
	import SkillPicker from '#lib/components/SkillPicker.svelte';
	import { money } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Service, Skill } from '#lib/types.ts';

	let services = $state<Service[]>([]);
	let skills = $state<Skill[]>([]);

	let title = $state('');
	let description = $state('');
	let serviceId = $state('');
	let budget = $state<number | null>(null);
	let deadline = $state('');
	let skillIds = $state<number[]>([]);
	let error = $state('');
	let busy = $state(false);

	// Optional AI help with the wording.
	let aiEnabled = $state(false);
	let idea = $state('');
	let drafting = $state(false);

	let chosenService = $derived(services.find((service) => service.service_id === Number(serviceId)));
	const tomorrow = new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString().slice(0, 10);

	onMount(async () => {
		[services, skills] = await Promise.all([api.get<Service[]>('/services'), api.get<Skill[]>('/skills')]);
		aiEnabled = await api.get<{ enabled: boolean }>('/ai/status').then((status) => status.enabled).catch(() => false);
	});

	async function draft() {
		drafting = true;
		try {
			const result = await api.post<{ title: string; description: string; suggested_skills: string[] }>(
				'/ai/draft-project',
				{ idea }
			);
			title = result.title;
			description = result.description;
			skillIds = skills.filter((skill) => result.suggested_skills.includes(skill.skill_name)).map((skill) => skill.skill_id);
			toast.success('Draft added below. Check it and change anything that is not right.');
		} catch (caught) {
			toast.error(errorMessage(caught));
		} finally {
			drafting = false;
		}
	}

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		error = '';
		if (skillIds.length === 0) {
			error = 'Choose at least one skill the project requires.';
			return;
		}
		busy = true;
		try {
			const result = await api.post<{ project_id: number }>('/projects', {
				title,
				description,
				service_id: Number(serviceId),
				budget: Number(budget),
				deadline,
				skill_ids: skillIds
			});
			toast.success('Project posted. Freelancers can now send proposals.');
			await goto(`/projects/${result.project_id}`);
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<PageHeader title="Post a project" description="Describe the work clearly. Freelancers decide whether to bid from what you write here." />

<div class="narrow stack-lg">
	{#if aiEnabled}
		<section class="panel stack">
			<h2>Start from a rough idea</h2>
			<Field label="Your idea in a sentence or two" textarea rows={3} bind:value={idea} maxlength={2000} hint="An AI model drafts a title, description and skills for you to edit. Nothing is posted until you choose Post project." />
			<div><Button loading={drafting} disabled={!idea.trim()} onclick={draft}>Draft it for me</Button></div>
		</section>
	{/if}

	<form class="panel form" onsubmit={submit}>
		{#if error}<p class="form-error" role="alert">{error}</p>{/if}

		<Field label="Title" bind:value={title} required maxlength={200} placeholder="For example: Customer churn prediction model" />
		<Field label="Description" textarea rows={7} bind:value={description} required maxlength={4000} hint="What should be built, what data you have, and what a finished result looks like." />

		<div>
			<Select label="Type of service" bind:value={serviceId} options={[...services.map((service) => ({ value: String(service.service_id), label: `${service.category_name}: ${service.service_name}` }))]} required />
			{#if chosenService}
				<p class="hint">{chosenService.description}. Typical starting price {money(chosenService.base_price)}.</p>
			{/if}
		</div>

		<div class="form-row">
			<Field label="Budget (USD)" type="number" bind:value={budget} required min="1" step="0.01" />
			<Field label="Deadline" type="date" bind:value={deadline} required min={tomorrow} />
		</div>

		<div>
			<p class="label">Skills required</p>
			<SkillPicker {skills} bind:selected={skillIds} />
			<p class="hint">{skillIds.length} chosen. These are used to suggest suitable freelancers.</p>
		</div>

		<div class="row">
			<Button variant="primary" type="submit" loading={busy}>Post project</Button>
			<Button href="/my-projects">Discard</Button>
		</div>
	</form>
</div>

