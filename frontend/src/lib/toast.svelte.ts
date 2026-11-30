// Short messages that appear at the bottom of the screen and fade away

import { untrack } from 'svelte';

export interface ToastMessage {
	id: number;
	kind: 'success' | 'error';
	text: string;
}

class Toasts {
	items = $state<ToastMessage[]>([]);
	private nextId = 1;

	private add(kind: ToastMessage['kind'], text: string) {
		const id = this.nextId++;
		this.items = [...untrack(() => this.items), { id, kind, text }].slice(-3);
		setTimeout(() => this.dismiss(id), kind === 'error' ? 7000 : 4000);
	}

	success(text: string) {
		this.add('success', text);
	}

	error(text: string) {
		this.add('error', text);
	}

	dismiss(id: number) {
		this.items = this.items.filter((item) => item.id !== id);
	}
}

export const toast = new Toasts();
