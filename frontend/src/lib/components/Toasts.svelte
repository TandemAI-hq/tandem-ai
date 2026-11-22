<script lang="ts">
	// Short messages shown as Material 3 "snackbars" at the bottom of the screen.
	// (Material Web has no snackbar component yet, so this follows the spec by hand:
	// inverse-surface colours, 4px corners, 48px tall.)
	import { toast } from '#lib/toast.svelte.ts';
	import IconButton from './IconButton.svelte';
</script>

<div class="snackbars" aria-live="polite">
	{#each toast.items as item (item.id)}
		<div class="snackbar" class:error={item.kind === 'error'} role={item.kind === 'error' ? 'alert' : 'status'}>
			{#if item.kind === 'error'}<md-icon aria-hidden="true">error</md-icon>{/if}
			<span class="text">{item.text}</span>
			<IconButton icon="close" label="Dismiss" onclick={() => toast.dismiss(item.id)} />
		</div>
	{/each}
</div>

<style>
	.snackbars {
		position: fixed;
		left: 50%;
		bottom: var(--space-5);
		transform: translateX(-50%);
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		z-index: 100;
		width: min(36rem, calc(100vw - 2rem));
		pointer-events: none;
	}
	.snackbar {
		pointer-events: auto;
		display: flex;
		align-items: center;
		gap: var(--space-3);
		min-height: 3rem;
		padding: var(--space-1) var(--space-1) var(--space-1) var(--space-4);
		border-radius: var(--shape-xs);
		background: var(--md-sys-color-inverse-surface);
		color: var(--md-sys-color-inverse-on-surface);
		font-size: 0.875rem;
		line-height: 1.25rem;
		box-shadow: 0 3px 8px rgb(0 0 0 / 0.3);
		animation: rise 200ms cubic-bezier(0.2, 0, 0, 1);
		--md-icon-button-icon-color: var(--md-sys-color-inverse-on-surface);
		--md-icon-button-hover-icon-color: var(--md-sys-color-inverse-on-surface);
		--md-icon-button-hover-state-layer-color: var(--md-sys-color-inverse-on-surface);
	}
	.text {
		flex: 1;
		padding: var(--space-2) 0;
	}
	.error > md-icon {
		color: var(--md-sys-color-inverse-primary);
	}
	@keyframes rise {
		from {
			opacity: 0;
			transform: translateY(8px);
		}
	}
</style>
