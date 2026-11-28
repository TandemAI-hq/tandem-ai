<script lang="ts">
	let { size = 24 }: { size?: number } = $props();
</script>

<span class="spinner" style="width: {size}px; height: {size}px" aria-label="Loading"></span>

<style>
	.spinner {
		display: inline-block;
		border: 3px solid #ddd;
		border-top-color: #555;
		border-radius: 50%;
		animation: spin 0.8s linear infinite;
	}
	@keyframes spin {
		to {
			transform: rotate(360deg);
		}
	}
</style>
