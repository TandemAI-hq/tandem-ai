<script lang="ts">
	// Rate the other side of a completed project.
	import { api, errorMessage } from '#lib/api.ts';
	import { toast } from '#lib/toast.svelte.ts';
	import Button from './Button.svelte';
	import Field from './Field.svelte';
	import RatingStars from './RatingStars.svelte';

	interface Props {
		projectId: number;
		/** Who is being reviewed, for the heading. */
		subject: string;
		onsaved: () => void;
	}

	let { projectId, subject, onsaved }: Props = $props();

	let rating = $state(0);
	let comment = $state('');
	let error = $state('');
	let busy = $state(false);

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		if (rating === 0) {
			error = 'Choose a rating from 1 to 5 stars.';
			return;
		}
		error = '';
		busy = true;
		try {
			await api.post(`/projects/${projectId}/reviews`, { rating, comment });
			toast.success('Review saved.');
			onsaved();
		} catch (caught) {
			error = errorMessage(caught);
		} finally {
			busy = false;
		}
	}
</script>

<form class="form" onsubmit={submit}>
	{#if error}<p class="form-error" role="alert">{error}</p>{/if}
	<div>
		<p class="label">How was working with {subject}?</p>
		<RatingStars value={rating} onchange={(value) => (rating = value)} />
	</div>
	<Field label="Comment" textarea rows={4} bind:value={comment} maxlength={2000} />
	<div><Button variant="primary" type="submit" loading={busy}>Save review</Button></div>
</form>
