<script lang="ts">
	// A Material 3 outlined text field (<md-outlined-text-field>).
	// It carries its own label, shows an asterisk when required, and
	// displays `hint` as supporting text underneath.
	import type { MdOutlinedTextField } from '@material/web/textfield/outlined-text-field.js';

	interface Props {
		label: string;
		value: string | number | null;
		type?: 'text' | 'email' | 'password' | 'number' | 'date' | 'search';
		textarea?: boolean;
		rows?: number;
		hint?: string;
		required?: boolean;
		placeholder?: string;
		autocomplete?: string;
		min?: number | string;
		max?: number | string;
		step?: number | string;
		maxlength?: number;
		/** A Material Symbols icon name shown at the start of the field. */
		icon?: string;
	}

	let {
		label,
		value = $bindable(),
		type = 'text',
		textarea = false,
		rows = 5,
		hint,
		required = false,
		placeholder,
		autocomplete,
		min,
		max,
		step,
		maxlength,
		icon
	}: Props = $props();

	let field = $state<MdOutlinedTextField>();

	// Copy a value set from outside (for example "pay the full amount") into
	// the field. While the user is typing we leave the field alone: writing
	// 12.5 back as they type "12." would delete the dot.
	$effect(() => {
		if (!field) return;
		const wanted = value === null || value === undefined ? '' : String(value);
		const same = type === 'number' ? field.value !== '' && Number(field.value) === value : field.value === wanted;
		if (!same && !(type === 'number' && field.value === '' && wanted === '')) field.value = wanted;
	});

	function handleInput() {
		if (!field) return;
		if (type === 'number') value = field.value === '' ? null : Number(field.value);
		else value = field.value;
	}
</script>

<md-outlined-text-field
	bind:this={field}
	{label}
	type={textarea ? 'textarea' : type}
	rows={textarea ? rows : undefined}
	{required}
	{placeholder}
	{autocomplete}
	{min}
	{max}
	{step}
	maxlength={maxlength}
	supporting-text={hint}
	oninput={handleInput}
>
	{#if icon}<md-icon slot="leading-icon" aria-hidden="true">{icon}</md-icon>{/if}
</md-outlined-text-field>

<style>
	md-outlined-text-field {
		width: 100%;
		resize: vertical;
	}
</style>
