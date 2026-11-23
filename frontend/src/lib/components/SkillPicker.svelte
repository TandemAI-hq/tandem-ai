<script lang="ts">
	// Checkboxes for choosing skills, grouped by AI area.
	import type { Skill } from '#lib/types.ts';
	import Checkbox from './Checkbox.svelte';

	interface Props {
		skills: Skill[];
		/** The ids of the ticked skills. */
		selected: number[];
	}

	let { skills, selected = $bindable() }: Props = $props();

	// Group the flat list by category name, keeping the API's order.
	let groups = $derived.by(() => {
		const byCategory = new Map<string, Skill[]>();
		for (const skill of skills) {
			const list = byCategory.get(skill.category_name) ?? [];
			list.push(skill);
			byCategory.set(skill.category_name, list);
		}
		return [...byCategory.entries()];
	});

	function toggle(skillId: number) {
		selected = selected.includes(skillId) ? selected.filter((id) => id !== skillId) : [...selected, skillId];
	}
</script>

<div class="groups">
	{#each groups as [category, list]}
		<fieldset>
			<legend>{category}</legend>
			{#each list as skill (skill.skill_id)}
				<Checkbox checked={selected.includes(skill.skill_id)} onchange={() => toggle(skill.skill_id)}>
					{skill.skill_name}
				</Checkbox>
			{/each}
		</fieldset>
	{/each}
</div>

<style>
	.groups {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr));
		gap: var(--space-4);
	}
	fieldset {
		border: 1px solid var(--md-sys-color-outline-variant);
		border-radius: var(--shape-md);
		margin: 0;
		padding: var(--space-2) var(--space-3) var(--space-2);
	}
	legend {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--md-sys-color-on-surface-variant);
		padding: 0 var(--space-2);
	}
</style>
