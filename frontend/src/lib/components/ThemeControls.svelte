<script lang="ts">
	// Two icon buttons for the top bar:
	//   * switch between light, dark and "follow my device"
	//   * open the Appearance dialog to pick a colour theme
	import { colourThemes, schemeVariables, theme, type Mode } from '#lib/theme.svelte.ts';
	import Button from './Button.svelte';
	import IconButton from './IconButton.svelte';
	import Modal from './Modal.svelte';

	let open = $state(false);

	const modes: { id: Mode; label: string; icon: string }[] = [
		{ id: 'light', label: 'Light', icon: 'light_mode' },
		{ id: 'dark', label: 'Dark', icon: 'dark_mode' },
		{ id: 'system', label: 'Follow my device', icon: 'routine' }
	];

	let current = $derived(modes.find((entry) => entry.id === theme.mode)!);

	// A small preview of each colour theme: its primary, secondary and
	// tertiary container colours in the mode that is showing now.
	let previews = $derived(
		colourThemes.map((entry) => {
			const colours = new Map(schemeVariables(entry.seed, theme.isDark));
			return {
				...entry,
				swatch: [
					colours.get('--md-sys-color-primary'),
					colours.get('--md-sys-color-secondary-container'),
					colours.get('--md-sys-color-tertiary-container')
				]
			};
		})
	);
</script>

<IconButton icon={current.icon} label="Colour mode: {current.label}. Select to change" onclick={() => theme.cycleMode()} />
<IconButton icon="palette" label="Appearance" onclick={() => (open = true)} />

<Modal bind:open title="Appearance">
	<div class="stack-lg">
		<div role="radiogroup" aria-label="Colour mode">
			<p class="label">Colour mode</p>
			{#each modes as mode}
				<!-- svelte-ignore a11y_label_has_associated_control (the control is the Material radio inside) -->
				<label class="mode">
					<md-radio name="mode" value={mode.id} checked={theme.mode === mode.id} onchange={() => theme.setMode(mode.id)}></md-radio>
					<md-icon aria-hidden="true">{mode.icon}</md-icon>
					{mode.label}
				</label>
			{/each}
		</div>

		<div>
			<p class="label">Colour theme</p>
			<p class="hint">Every colour in the app is generated from the one you choose, following Material 3.</p>
			<div class="themes" role="radiogroup" aria-label="Colour theme">
				{#each previews as entry}
					<button
						type="button"
						class="theme"
						role="radio"
						aria-checked={theme.colour === entry.id}
						onclick={() => theme.setColour(entry.id)}
					>
						<span class="swatch" aria-hidden="true">
							{#each entry.swatch as colour}<span style:background={colour}></span>{/each}
						</span>
						<span>{entry.name}</span>
						{#if theme.colour === entry.id}<md-icon aria-hidden="true">check</md-icon>{/if}
					</button>
				{/each}
			</div>
		</div>

		<div class="actions"><Button variant="primary" onclick={() => (open = false)}>Done</Button></div>
	</div>
</Modal>

<style>
	.mode {
		display: flex;
		align-items: center;
		gap: var(--space-3);
		margin: 0;
		min-height: 3rem;
		font-weight: 400;
		font-size: 1rem;
		cursor: pointer;
		color: var(--md-sys-color-on-surface);
	}
	.mode md-icon {
		color: var(--md-sys-color-on-surface-variant);
	}
	.themes {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(9.5rem, 1fr));
		gap: var(--space-2);
		margin-top: var(--space-3);
	}
	.theme {
		display: flex;
		align-items: center;
		gap: var(--space-3);
		font: inherit;
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--md-sys-color-on-surface);
		background: none;
		border: 1px solid var(--md-sys-color-outline-variant);
		border-radius: var(--shape-md);
		padding: var(--space-2) var(--space-3);
		min-height: 3rem;
		cursor: pointer;
		text-align: left;
	}
	.theme:hover {
		background: color-mix(in srgb, var(--md-sys-color-on-surface) 8%, transparent);
	}
	.theme[aria-checked='true'] {
		background: var(--md-sys-color-secondary-container);
		color: var(--md-sys-color-on-secondary-container);
		border-color: transparent;
	}
	.theme md-icon {
		margin-left: auto;
		--md-icon-size: 18px;
	}
	.swatch {
		display: flex;
		width: 2rem;
		height: 2rem;
		border-radius: 50%;
		overflow: hidden;
		flex: none;
		border: 1px solid var(--md-sys-color-outline-variant);
	}
	.swatch span {
		flex: 1;
	}
	.actions {
		display: flex;
		justify-content: flex-end;
	}
</style>
