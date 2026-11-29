// Material 3 theme.

import {
	argbFromHex,
	Blend,
	Hct,
	hexFromArgb,
	MaterialDynamicColors,
	SchemeTonalSpot,
	TonalPalette
} from '@material/material-color-utilities';

export type Mode = 'system' | 'light' | 'dark';

export const colourThemes = [
	{ id: 'indigo', name: 'Indigo', seed: '#3F51B5' },
	{ id: 'teal', name: 'Teal', seed: '#00796B' },
	{ id: 'forest', name: 'Forest', seed: '#33691E' },
	{ id: 'plum', name: 'Plum', seed: '#7B1FA2' },
	{ id: 'ember', name: 'Ember', seed: '#C2410C' },
	{ id: 'slate', name: 'Slate', seed: '#455A64' }
] as const;

export type ColourThemeId = (typeof colourThemes)[number]['id'];

// Material colour roles
const roles = [
	'primary', 'onPrimary', 'primaryContainer', 'onPrimaryContainer',
	'secondary', 'onSecondary', 'secondaryContainer', 'onSecondaryContainer',
	'tertiary', 'onTertiary', 'tertiaryContainer', 'onTertiaryContainer',
	'error', 'onError', 'errorContainer', 'onErrorContainer',
	'background', 'onBackground',
	'surface', 'onSurface', 'surfaceVariant', 'onSurfaceVariant',
	'surfaceDim', 'surfaceBright',
	'surfaceContainerLowest', 'surfaceContainerLow', 'surfaceContainer',
	'surfaceContainerHigh', 'surfaceContainerHighest',
	'outline', 'outlineVariant',
	'inverseSurface', 'inverseOnSurface', 'inversePrimary',
	'shadow', 'scrim', 'surfaceTint'
] as const;

/** 'surfaceContainerHigh' -> 'surface-container-high' */
const kebab = (name: string) => name.replace(/[A-Z]/g, (letter) => '-' + letter.toLowerCase());

/**
 * Material 3 has no built-in "success" or "warning" colours, so we add two
 * custom ones the way the guidelines describe: take a green and an amber,
 */
function customColour(name: string, hex: string, seed: number, dark: boolean): [string, string][] {
	const palette = TonalPalette.fromInt(Blend.harmonize(argbFromHex(hex), seed));
	const tones = dark ? [80, 20, 30, 90] : [40, 100, 90, 10];
	return [
		[`--app-${name}`, hexFromArgb(palette.tone(tones[0]))],
		[`--app-on-${name}`, hexFromArgb(palette.tone(tones[1]))],
		[`--app-${name}-container`, hexFromArgb(palette.tone(tones[2]))],
		[`--app-on-${name}-container`, hexFromArgb(palette.tone(tones[3]))]
	];
}

/** Every CSS variable for one seed colour in one mode. */
export function schemeVariables(seedHex: string, dark: boolean): [string, string][] {
	const seed = argbFromHex(seedHex);
	const scheme = new SchemeTonalSpot(Hct.fromInt(seed), dark, 0);
	const variables: [string, string][] = roles.map((role) => [
		`--md-sys-color-${kebab(role)}`,
		hexFromArgb(MaterialDynamicColors[role].getArgb(scheme))
	]);
	return [
		...variables,
		...customColour('success', '#2E7D32', seed, dark),
		...customColour('warning', '#B26A00', seed, dark)
	];
}

const STORAGE_KEY = 'tandem-theme';

class Theme {
	mode = $state<Mode>('system');
	colour = $state<ColourThemeId>('indigo');
	/** system mode */
	private deviceDark = $state(false);

	/** True when on the dark scheme in screen right now */
	get isDark(): boolean {
		return this.mode === 'dark' || (this.mode === 'system' && this.deviceDark);
	}

	get seed(): string {
		return colourThemes.find((entry) => entry.id === this.colour)?.seed ?? colourThemes[0].seed;
	}

	/** Read the saved choice and start device setting */
	start() {
		try {
			const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}');
			if (['system', 'light', 'dark'].includes(saved.mode)) this.mode = saved.mode;
			if (colourThemes.some((entry) => entry.id === saved.colour)) this.colour = saved.colour;
		} catch {
			// Nothing saved, or storage is unavailable: keep the defaults.
		}
		const query = window.matchMedia('(prefers-color-scheme: dark)');
		this.deviceDark = query.matches;
		query.addEventListener('change', (event) => (this.deviceDark = event.matches));
		this.apply();
	}

	setMode(mode: Mode) {
		this.mode = mode;
		this.save();
	}

	setColour(colour: ColourThemeId) {
		this.colour = colour;
		this.save();
	}

	/** Light -> dark -> follow device -> light ... */
	cycleMode() {
		this.setMode(this.mode === 'light' ? 'dark' : this.mode === 'dark' ? 'system' : 'light');
	}

	private save() {
		try {
			localStorage.setItem(STORAGE_KEY, JSON.stringify({ mode: this.mode, colour: this.colour }));
		} catch {
			// not worth an error.
		}
		this.apply();
	}

	/** Write the scheme to the page. */
	apply() {
		const root = document.documentElement;
		for (const [name, value] of schemeVariables(this.seed, this.isDark)) {
			root.style.setProperty(name, value);
		}
		
		// Tells the browser to draw its own parts (scrollbars, date pickers) to match.
		root.style.colorScheme = this.isDark ? 'dark' : 'light';
		root.dataset.mode = this.isDark ? 'dark' : 'light';
	}
}

export const theme = new Theme();
