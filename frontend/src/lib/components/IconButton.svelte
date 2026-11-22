<script lang="ts">
	// A Material 3 icon button (<md-icon-button>): a button that shows only an
	// icon, so it must always be given a label for screen readers.
	interface Props {
		icon: string;
		label: string;
		/** Draw the icon filled in, for example a chosen star. */
		filled?: boolean;
		onclick: (event: MouseEvent) => void;
	}

	let { icon, label, filled = false, onclick, ...rest }: Props & Record<string, unknown> = $props();
</script>

<!-- Svelte's checker does not know that <md-icon-button> is a real button
     inside (it is focusable and works with Enter and Space), so the two
     warnings it would raise here are switched off. -->
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<!-- type="button" matters: Material buttons submit the form they are in
     unless told otherwise, and an icon button should never do that. -->
<md-icon-button type="button" aria-label={label} title={label} {onclick} {...rest}>
	<md-icon class:filled>{icon}</md-icon>
</md-icon-button>

<style>
	.filled {
		font-variation-settings: 'FILL' 1;
	}
</style>
