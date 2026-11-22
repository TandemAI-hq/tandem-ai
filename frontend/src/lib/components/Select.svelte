<script lang="ts">
	// A Material 3 outlined select (<md-outlined-select>).
	import type { MdOutlinedSelect } from '@material/web/select/outlined-select.js';

	interface Option {
		value: string;
		label: string;
	}

	interface Props {
		label: string;
		/** The chosen option's value. '' means nothing chosen. */
		value: string;
		options: Option[];
		required?: boolean;
		hint?: string;
		onchange?: (value: string) => void;
	}

	let { label, value = $bindable(), options, required = false, hint, onchange }: Props = $props();

	let select = $state<MdOutlinedSelect>();

	// Keep the component showing the right option when `value` is changed
	// from outside, or when the options arrive after the value.
	$effect(() => {
		options;
		if (select && select.value !== value) select.value = value;
	});

	function handleChange() {
		if (!select) return;
		value = select.value;
		onchange?.(value);
	}
</script>

<md-outlined-select bind:this={select} {label} {required} supporting-text={hint} onchange={handleChange}>
	{#each options as option (option.value)}
		<md-select-option value={option.value} selected={option.value === value}>
			<div slot="headline">{option.label}</div>
		</md-select-option>
	{/each}
</md-outlined-select>

<style>
	md-outlined-select {
		width: 100%;
		min-width: 0;
	}
</style>
