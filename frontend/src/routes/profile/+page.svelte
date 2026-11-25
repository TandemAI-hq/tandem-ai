<script lang="ts">
	// Edit your own profile. Freelancers also manage their skills and services here.
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import Checkbox from '#lib/components/Checkbox.svelte';
	import Field from '#lib/components/Field.svelte';
	import Select from '#lib/components/Select.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import { money } from '#lib/format.ts';
	import { session } from '#lib/session.svelte.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Service, Skill } from '#lib/types.ts';

	const isFreelancer = session.is('freelancer');
	const levelOptions = ['Beginner', 'Intermediate', 'Expert'].map((level) => ({ value: level, label: level }));

	let loaded = $state(false);
	let saving = $state('');

	// Freelancer details
	let fullName = $state('');
	let headline = $state('');
	let bio = $state('');
	let hourlyRate = $state<number | null>(0);
	let experienceYears = $state<number | null>(0);
	// Client details
	let contactName = $state('');
	let organisationName = $state('');
	// Shared
	let country = $state('');

	// Skills: skill_id -> level, for the ticked ones only.
	let allSkills = $state<Skill[]>([]);
	let mySkills = $state<Record<number, string>>({});
	// Services: service_id -> price, for the ticked ones only.
	let allServices = $state<Service[]>([]);
	let myServices = $state<Record<number, number | null>>({});

	let skillGroups = $derived.by(() => {
		const groups = new Map<string, Skill[]>();
		for (const skill of allSkills) groups.set(skill.category_name, [...(groups.get(skill.category_name) ?? []), skill]);
		return [...groups.entries()];
	});

	onMount(async () => {
		try {
			if (isFreelancer) {
				const [profile, skills, services] = await Promise.all([
					api.get<any>(`/freelancers/${session.user?.freelancer_id}`),
					api.get<Skill[]>('/skills'),
					api.get<Service[]>('/services')
				]);
				fullName = profile.full_name;
				headline = profile.headline;
				bio = profile.bio;
				hourlyRate = profile.hourly_rate;
				experienceYears = profile.experience_years;
				country = profile.country;
				allSkills = skills;
				allServices = services;
				for (const skill of profile.skills) mySkills[skill.skill_id] = skill.proficiency;
				for (const service of profile.services) myServices[service.service_id] = service.price;
			} else {
				const profile = await api.get<any>(`/clients/${session.user?.client_id}`);
				contactName = profile.contact_name;
				organisationName = profile.organisation_name ?? '';
				country = profile.country;
			}
			loaded = true;
		} catch (caught) {
			toast.error(errorMessage(caught));
		}
	});

	/** Run a save, showing which section is busy and reporting the result. */
	async function save(section: string, action: () => Promise<unknown>, message: string) {
		saving = section;
		try {
			await action();
			toast.success(message);
		} catch (caught) {
			toast.error(errorMessage(caught));
		} finally {
			saving = '';
		}
	}

	function saveDetails(event: SubmitEvent) {
		event.preventDefault();
		save(
			'details',
			async () => {
				if (isFreelancer) {
					await api.put('/freelancers/me', {
						full_name: fullName,
						headline,
						bio,
						hourly_rate: Number(hourlyRate),
						country,
						experience_years: Number(experienceYears)
					});
				} else {
					await api.put('/clients/me', { contact_name: contactName, organisation_name: organisationName || null, country });
				}
				await session.refresh(); // the name in the sidebar may have changed
			},
			'Profile saved.'
		);
	}

	function toggleSkill(skillId: number) {
		if (skillId in mySkills) delete mySkills[skillId];
		else mySkills[skillId] = 'Intermediate';
	}

	function saveSkills() {
		const body = Object.entries(mySkills).map(([skillId, proficiency]) => ({ skill_id: Number(skillId), proficiency }));
		save('skills', () => api.put('/freelancers/me/skills', body), 'Skills saved.');
	}

	function toggleService(service: Service) {
		if (service.service_id in myServices) delete myServices[service.service_id];
		else myServices[service.service_id] = service.base_price;
	}

	function saveServices() {
		const body = Object.entries(myServices).map(([serviceId, price]) => ({ service_id: Number(serviceId), price: Number(price) }));
		save('services', () => api.put('/freelancers/me/services', body), 'Services saved.');
	}
</script>

<PageHeader title="Profile" description={isFreelancer ? 'Clients see this when they compare proposals.' : 'Freelancers see this on your projects.'}>
	{#snippet actions()}
		<Button href={isFreelancer ? `/freelancers/${session.user?.freelancer_id}` : `/clients/${session.user?.client_id}`}>
			View public profile
		</Button>
	{/snippet}
</PageHeader>

{#if !loaded}
	<p class="muted">Loading…</p>
{:else}
	<div class="narrow stack-lg">
		<form class="panel form" onsubmit={saveDetails}>
			<h2>Your details</h2>
			{#if isFreelancer}
				<Field label="Name" bind:value={fullName} required />
				<Field label="Headline" bind:value={headline} maxlength={200} hint="One line saying what you do." />
				<Field label="About you" textarea bind:value={bio} maxlength={2000} />
				<div class="form-row">
					<Field label="Hourly rate (USD)" type="number" bind:value={hourlyRate} min="0" step="0.5" required />
					<Field label="Years of experience" type="number" bind:value={experienceYears} min="0" step="1" required />
					<Field label="Country" bind:value={country} />
				</div>
			{:else}
				<Field label="Contact name" bind:value={contactName} required />
				<Field label="Organisation name" bind:value={organisationName} hint="Leave empty if you hire as an individual." />
				<Field label="Country" bind:value={country} />
			{/if}
			<div><Button variant="primary" type="submit" loading={saving === 'details'}>Save details</Button></div>
		</form>

		{#if isFreelancer}
			<section class="panel stack">
				<div>
					<h2>Skills</h2>
					<p class="muted small">Tick the skills you have and set your level in each. Clients are shown freelancers whose skills match their project.</p>
				</div>
				{#each skillGroups as [category, skills]}
					<fieldset>
						<legend>{category}</legend>
						{#each skills as skill}
							<div class="pick">
								<Checkbox checked={skill.skill_id in mySkills} onchange={() => toggleSkill(skill.skill_id)}>
									{skill.skill_name}
								</Checkbox>
								{#if skill.skill_id in mySkills}
									<div class="extra">
										<Select label="Level" bind:value={mySkills[skill.skill_id]} options={levelOptions} />
									</div>
								{/if}
							</div>
						{/each}
					</fieldset>
				{/each}
				<div><Button variant="primary" loading={saving === 'skills'} onclick={saveSkills}>Save skills</Button></div>
			</section>

			<section class="panel stack">
				<div>
					<h2>Services you offer</h2>
					<p class="muted small">Tick a service and set the price you usually start from.</p>
				</div>
				<div>
					{#each allServices as service}
						<div class="pick">
							<Checkbox checked={service.service_id in myServices} onchange={() => toggleService(service)}>
								{service.service_name}
								<span class="cell-sub">{service.category_name}, typically from {money(service.base_price)}</span>
							</Checkbox>
							{#if service.service_id in myServices}
								<div class="extra">
									<Field label="Your price (USD)" type="number" min="1" step="1" required bind:value={myServices[service.service_id]} />
								</div>
							{/if}
						</div>
					{/each}
				</div>
				<div><Button variant="primary" loading={saving === 'services'} onclick={saveServices}>Save services</Button></div>
			</section>
		{/if}
	</div>
{/if}

<style>
	fieldset {
		border: 1px solid var(--md-sys-color-outline-variant);
		border-radius: var(--shape-md);
		margin: 0;
		padding: var(--space-2) var(--space-4);
	}
	legend {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--md-sys-color-on-surface-variant);
		padding: 0 var(--space-2);
	}
	.pick {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: var(--space-4);
		flex-wrap: wrap;
		padding: var(--space-2) 0;
		border-bottom: 1px solid var(--md-sys-color-outline-variant);
	}
	.pick:last-child {
		border-bottom: none;
	}
	.extra {
		width: 13rem;
	}
</style>
