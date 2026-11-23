<script lang="ts">
	// Administrators manage the AI areas, skills and services everyone chooses from.
	import type { MdTabs } from '@material/web/tabs/tabs.js';
	import { onMount } from 'svelte';
	import { api, errorMessage } from '#lib/api.ts';
	import Button from '#lib/components/Button.svelte';
	import Confirm from '#lib/components/Confirm.svelte';
	import Field from '#lib/components/Field.svelte';
	import Modal from '#lib/components/Modal.svelte';
	import PageHeader from '#lib/components/PageHeader.svelte';
	import Select from '#lib/components/Select.svelte';
	import { money } from '#lib/format.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import type { Category, Service, Skill } from '#lib/types.ts';

	type Kind = 'category' | 'skill' | 'service';

	const tabs: { kind: Kind; label: string; plural: string; path: string }[] = [
		{ kind: 'skill', label: 'Skill', plural: 'Skills', path: '/skills' },
		{ kind: 'service', label: 'Service', plural: 'Services', path: '/services' },
		{ kind: 'category', label: 'AI area', plural: 'AI areas', path: '/categories' }
	];

	let tab = $state<Kind>('skill');
	let current = $derived(tabs.find((entry) => entry.kind === tab)!);

	let categories = $state<Category[]>([]);
	let skills = $state<Skill[]>([]);
	let services = $state<Service[]>([]);

	// The add / edit form. `editingId` is null when adding.
	let formOpen = $state(false);
	let editingId = $state<number | null>(null);
	let name = $state('');
	let description = $state('');
	let categoryId = $state('');
	let basePrice = $state<number | null>(null);
	let formError = $state('');
	let saving = $state(false);

	let deleting = $state<{ id: number; name: string } | null>(null);

	async function load() {
		[categories, skills, services] = await Promise.all([
			api.get<Category[]>('/categories'),
			api.get<Skill[]>('/skills'),
			api.get<Service[]>('/services')
		]);
	}

	function openAdd() {
		editingId = null;
		name = '';
		description = '';
		categoryId = categories[0] ? String(categories[0].category_id) : '';
		basePrice = null;
		formError = '';
		formOpen = true;
	}

	function openEdit(id: number, itemName: string, itemDescription: string, itemCategoryId?: number, itemPrice?: number) {
		editingId = id;
		name = itemName;
		description = itemDescription;
		categoryId = itemCategoryId ? String(itemCategoryId) : '';
		basePrice = itemPrice ?? null;
		formError = '';
		formOpen = true;
	}

	async function save(event: SubmitEvent) {
		event.preventDefault();
		formError = '';
		saving = true;
		// Each kind of item has its own name column.
		const body =
			tab === 'category'
				? { category_name: name, description }
				: tab === 'skill'
					? { category_id: Number(categoryId), skill_name: name, description }
					: { category_id: Number(categoryId), service_name: name, description, base_price: Number(basePrice) };
		try {
			if (editingId === null) await api.post(current.path, body);
			else await api.put(`${current.path}/${editingId}`, body);
			toast.success(`${current.label} saved.`);
			formOpen = false;
			await load();
		} catch (caught) {
			formError = errorMessage(caught);
		} finally {
			saving = false;
		}
	}

	async function remove() {
		if (!deleting) return;
		try {
			await api.del(`${current.path}/${deleting.id}`);
			toast.success(`${current.label} deleted.`);
		} catch (caught) {
			// For example: "This skill is in use and cannot be deleted".
			toast.error(errorMessage(caught));
		}
		await load();
	}

	onMount(load);
</script>

<PageHeader title="Skills and services" description="Freelancers pick from these lists on their profiles, and clients pick from them when posting projects.">
	{#snippet actions()}
		<Button variant="primary" onclick={openAdd}>Add {current.label.toLowerCase()}</Button>
	{/snippet}
</PageHeader>

<!-- Material 3 tabs. The change event says which tab is now active. -->
<md-tabs
	class="tabs"
	aria-label="Catalogue"
	onchange={(event: Event) => (tab = tabs[(event.target as MdTabs).activeTabIndex].kind)}
>
	{#each tabs as entry}
		<md-primary-tab active={tab === entry.kind}>
			{entry.plural} ({entry.kind === 'skill' ? skills.length : entry.kind === 'service' ? services.length : categories.length})
		</md-primary-tab>
	{/each}
</md-tabs>

<section class="panel panel-flush">
	<div class="table-wrap">
		<table>
			{#if tab === 'skill'}
				<thead>
					<tr><th scope="col">Skill</th><th scope="col">AI area</th><th scope="col"><span class="visually-hidden">Actions</span></th></tr>
				</thead>
				<tbody>
					{#each skills as skill (skill.skill_id)}
						<tr>
							<td><strong>{skill.skill_name}</strong><span class="cell-sub">{skill.description}</span></td>
							<td>{skill.category_name}</td>
							<td class="num">
								<Button small onclick={() => openEdit(skill.skill_id, skill.skill_name, skill.description, skill.category_id)}>Edit</Button>
								<Button small variant="danger" onclick={() => (deleting = { id: skill.skill_id, name: skill.skill_name })}>Delete</Button>
							</td>
						</tr>
					{/each}
				</tbody>
			{:else if tab === 'service'}
				<thead>
					<tr><th scope="col">Service</th><th scope="col">AI area</th><th scope="col" class="num">Base price</th><th scope="col"><span class="visually-hidden">Actions</span></th></tr>
				</thead>
				<tbody>
					{#each services as service (service.service_id)}
						<tr>
							<td><strong>{service.service_name}</strong><span class="cell-sub">{service.description}</span></td>
							<td>{service.category_name}</td>
							<td class="num">{money(service.base_price)}</td>
							<td class="num">
								<Button small onclick={() => openEdit(service.service_id, service.service_name, service.description, service.category_id, service.base_price)}>Edit</Button>
								<Button small variant="danger" onclick={() => (deleting = { id: service.service_id, name: service.service_name })}>Delete</Button>
							</td>
						</tr>
					{/each}
				</tbody>
			{:else}
				<thead>
					<tr><th scope="col">AI area</th><th scope="col" class="num">Skills</th><th scope="col" class="num">Services</th><th scope="col"><span class="visually-hidden">Actions</span></th></tr>
				</thead>
				<tbody>
					{#each categories as category (category.category_id)}
						<tr>
							<td><strong>{category.category_name}</strong><span class="cell-sub">{category.description}</span></td>
							<td class="num">{category.skill_count}</td>
							<td class="num">{category.service_count}</td>
							<td class="num">
								<Button small onclick={() => openEdit(category.category_id, category.category_name, category.description)}>Edit</Button>
								<Button small variant="danger" onclick={() => (deleting = { id: category.category_id, name: category.category_name })}>Delete</Button>
							</td>
						</tr>
					{/each}
				</tbody>
			{/if}
		</table>
	</div>
</section>

<Modal bind:open={formOpen} title="{editingId === null ? 'Add' : 'Edit'} {current.label.toLowerCase()}">
	<form class="form" onsubmit={save}>
		{#if formError}<p class="form-error" role="alert">{formError}</p>{/if}
		<Field label="Name" bind:value={name} required maxlength={150} />
		{#if tab !== 'category'}
			<div>
				<Select label="AI area" bind:value={categoryId} options={[...categories.map((category) => ({ value: String(category.category_id), label: category.category_name }))]} required />
			</div>
		{/if}
		{#if tab === 'service'}
			<Field label="Base price (USD)" type="number" bind:value={basePrice} required min="1" step="1" />
		{/if}
		<Field label="Description" bind:value={description} maxlength={500} />
		<div class="row">
			<Button variant="primary" type="submit" loading={saving}>Save {current.label.toLowerCase()}</Button>
			<Button onclick={() => (formOpen = false)}>Discard</Button>
		</div>
	</form>
</Modal>

<Confirm
	bind:open={() => deleting !== null, (open) => { if (!open) deleting = null; }}
	title="Delete {deleting?.name}?"
	message="It can only be deleted if nothing uses it. If a freelancer or project still refers to it, you will be told and nothing changes."
	confirmLabel="Delete {current.label.toLowerCase()}"
	onconfirm={remove}
/>

<style>
	.tabs {
		margin-bottom: var(--space-4);
		--md-primary-tab-container-color: transparent;
	}
	td.num :global(.button) {
		margin-left: var(--space-1);
	}
</style>
