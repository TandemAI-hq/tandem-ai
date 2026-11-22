<script lang="ts">
	// A Material Symbols icon, by name (see https://fonts.google.com/icons).
	// Icons are decoration here: the text next to them carries the meaning.
	let { name, filled = false }: { name: string; filled?: boolean } = $props();
</script>

<md-icon aria-hidden="true" class:filled>{name}</md-icon>

<style>
	.filled {
		font-variation-settings: 'FILL' 1;
	}
</style>
