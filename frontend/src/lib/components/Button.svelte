<script lang="ts">
	// A Material 3 button. `variant` picks which Material button is used:
	//   primary   -> <md-filled-button>        the main action on a page
	//   tonal     -> <md-filled-tonal-button>  an important secondary action
	//   secondary -> <md-outlined-button>      an ordinary action
	//   danger    -> <md-outlined-button> in the error colour, for actions that cannot be undone
	//   quiet     -> <md-text-button>          a low-emphasis action
	// With `href` the button navigates like a link.
	import { goto } from '$app/navigation';
	import type { Snippet } from 'svelte';

	interface Props {
		children: Snippet;
		variant?: 'primary' | 'tonal' | 'secondary' | 'danger' | 'quiet';
		href?: string;
		type?: 'button' | 'submit';
		/** A Material Symbols icon name shown before the label. */
		icon?: string;
		small?: boolean;
		disabled?: boolean;
		/** Shows the button as busy and stops double clicks. */
		loading?: boolean;
		onclick?: (event: MouseEvent) => void;
	}

	let {
		children,
		variant = 'secondary',
		href,
		type = 'button',
		icon,
		small = false,
		disabled = false,
		loading = false,
		onclick
	}: Props = $props();

	const tags = {
		primary: 'md-filled-button',
		tonal: 'md-filled-tonal-button',
		secondary: 'md-outlined-button',
		danger: 'md-outlined-button',
		quiet: 'md-text-button'
	};

	// Properties of the Material button element itself.
	let elementProps = $derived({ href, type, disabled: disabled || loading, 'aria-busy': loading });

	function handleClick(event: MouseEvent) {
		if (href) {
			// Move to the page without reloading the whole app.
			event.preventDefault();
			goto(href);
			return;
		}
		onclick?.(event);
	}
</script>

<!-- These are Material Web buttons: real, keyboard-operable buttons that
     Svelte's checker cannot recognise as such. -->
<!-- svelte-ignore a11y_no_static_element_interactions -->
<svelte:element
	this={tags[variant]}
	class="button"
	class:danger={variant === 'danger'}
	class:small
	{...elementProps}
	onclick={handleClick}
>
	{#if loading}
		<md-circular-progress slot="icon" indeterminate aria-hidden="true"></md-circular-progress>
	{:else if icon}
		<md-icon slot="icon" aria-hidden="true">{icon}</md-icon>
	{/if}
	{@render children()}
</svelte:element>

<style>
	.danger {
		--md-outlined-button-label-text-color: var(--md-sys-color-error);
		--md-outlined-button-hover-label-text-color: var(--md-sys-color-error);
		--md-outlined-button-focus-label-text-color: var(--md-sys-color-error);
		--md-outlined-button-pressed-label-text-color: var(--md-sys-color-error);
		--md-outlined-button-icon-color: var(--md-sys-color-error);
		--md-outlined-button-hover-icon-color: var(--md-sys-color-error);
		--md-outlined-button-hover-state-layer-color: var(--md-sys-color-error);
		--md-outlined-button-pressed-state-layer-color: var(--md-sys-color-error);
		--md-outlined-button-outline-color: var(--md-sys-color-error);
	}
	/* A denser button for table rows. */
	.small {
		--md-filled-button-container-height: 32px;
		--md-filled-tonal-button-container-height: 32px;
		--md-outlined-button-container-height: 32px;
		--md-text-button-container-height: 32px;
		--md-filled-button-leading-space: 16px;
		--md-filled-button-trailing-space: 16px;
		--md-outlined-button-leading-space: 16px;
		--md-outlined-button-trailing-space: 16px;
	}
	md-circular-progress {
		--md-circular-progress-size: 18px;
		--md-circular-progress-active-indicator-width: 14;
	}
</style>
