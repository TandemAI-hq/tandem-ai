<script lang="ts">
	// A list of reviews with star ratings.
	import { date } from '#lib/format.ts';
	import type { Review } from '#lib/types.ts';
	import EmptyState from './EmptyState.svelte';
	import RatingStars from './RatingStars.svelte';

	let { reviews, emptyTitle = 'No reviews yet' }: { reviews: Review[]; emptyTitle?: string } = $props();
</script>

{#if reviews.length === 0}
	<EmptyState title={emptyTitle} />
{:else}
	<ul class="reviews">
		{#each reviews as review (review.review_id)}
			<li>
				<div class="row-between">
					<RatingStars value={review.rating} />
					<span class="muted small">{date(review.created_at)}</span>
				</div>
				{#if review.comment}<p class="comment">{review.comment}</p>{/if}
				<p class="muted small">
					{#if review.reviewer_name}{review.reviewer_name}{/if}{#if review.reviewer_name && review.project_title}, on {/if}{#if review.project_title}<a href="/projects/{review.project_id}">{review.project_title}</a>{/if}
				</p>
			</li>
		{/each}
	</ul>
{/if}

<style>
	.reviews {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	li {
		padding: var(--space-4) var(--space-5);
		border-bottom: 1px solid var(--md-sys-color-outline-variant);
	}
	li:last-child {
		border-bottom: none;
	}
	.comment {
		margin: var(--space-2) 0;
		max-width: 68ch;
	}
</style>
