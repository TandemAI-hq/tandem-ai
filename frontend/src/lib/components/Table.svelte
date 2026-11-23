<script lang="ts">
	// A simple table driven by a list of column descriptions.
	// Used for lists and for the report pages, which show exactly what a
	// database view returns.
	import { date, money, month, number } from '#lib/format.ts';
	import type { Column, Row } from '#lib/types.ts';
	import Badge from './Badge.svelte';
	import EmptyState from './EmptyState.svelte';
	import RatingStars from './RatingStars.svelte';

	interface Props {
		columns: Column[];
		rows: Row[];
		emptyTitle?: string;
		emptyText?: string;
		caption?: string;
	}

	let { columns, rows, emptyTitle = 'Nothing to show yet', emptyText, caption }: Props = $props();

	function text(row: Row, column: Column): string {
		const value = row[column.key];
		if (value === null || value === undefined || value === '') return '';
		if (column.kind === 'money') return money(value);
		if (column.kind === 'number') return number(value);
		if (column.kind === 'date') return date(value);
		if (column.kind === 'month') return month(value);
		return String(value);
	}

	const isNumeric = (column: Column) => column.kind === 'money' || column.kind === 'number';
</script>

{#if rows.length === 0}
	<EmptyState title={emptyTitle} text={emptyText} />
{:else}
	<div class="table-wrap">
		<table>
			{#if caption}<caption class="muted small">{caption}</caption>{/if}
			<thead>
				<tr>
					{#each columns as column}
						<th class:num={isNumeric(column)} scope="col">{column.label}</th>
					{/each}
				</tr>
			</thead>
			<tbody>
				{#each rows as row}
					<tr>
						{#each columns as column}
							<td class:num={isNumeric(column)} class:nowrap={column.kind === 'date' || column.kind === 'month'}>
								{#if column.kind === 'status'}
									{#if row[column.key]}<Badge status={row[column.key]} />{:else}<span class="muted">None</span>{/if}
								{:else if column.kind === 'rating'}
									{#if row[column.key]}<RatingStars value={row[column.key]} showNumber />{:else}<span class="muted">No ratings</span>{/if}
								{:else if column.href}
									<a href={column.href(row)}>{text(row, column)}</a>
								{:else}
									{text(row, column) || '–'}
								{/if}
								{#if column.sub}<span class="cell-sub">{column.sub(row)}</span>{/if}
							</td>
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
{/if}

<style>
	caption {
		caption-side: bottom;
		text-align: left;
		padding: var(--space-3) var(--space-4);
	}
</style>
