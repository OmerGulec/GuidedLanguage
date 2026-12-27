<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Count {
		amount: number;
		/** The list of what is counted, opened by the number while it counts anything. */
		href: string;
	}

	interface Row {
		name: string;
		counts: Count[];
	}

	interface Props {
		label: string;
		columns: string[];
		rows: Row[];
		/** The last row, which the others add up to. */
		total: Row;
		/** Said before a row's name. */
		mark: Snippet<[number]>;
		/** The list open beside the table, where there is one. */
		current?: string | undefined;
	}

	let { label, columns, rows, total, mark, current }: Props = $props();
</script>

{#snippet counts(row: Row)}
	{#each row.counts as count, n (n)}
		<td>
			{#if count.amount > 0}
				<a href={count.href} aria-current={count.href === current ? 'page' : undefined}
					>{count.amount.toLocaleString('en')}</a
				>
			{:else}0{/if}
		</td>
	{/each}
{/snippet}

<table aria-label={label}>
	<thead>
		<tr>
			<td></td>
			{#each columns as column (column)}<th scope="col">{column}</th>{/each}
		</tr>
	</thead>
	<tbody>
		{#each rows as row, n (row.name)}
			<tr>
				<th scope="row">{@render mark(n)}{row.name}</th>
				{@render counts(row)}
			</tr>
		{/each}
	</tbody>
	<tfoot>
		<tr>
			<th scope="row">{total.name}</th>
			{@render counts(total)}
		</tr>
	</tfoot>
</table>

<style>
	table {
		box-sizing: border-box;
		width: 100%;
		max-width: 34rem;
		border-collapse: collapse;
		border-top: var(--rule) solid var(--ink);
		border-bottom: var(--rule) solid var(--ink);
	}

	th {
		font-weight: 400;
		text-align: left;
	}

	td,
	thead th {
		text-align: right;
	}

	td,
	th {
		height: var(--tap-height);
		padding: 0;
	}

	td,
	thead th {
		padding-left: var(--space-3);
	}

	thead th {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	tbody th,
	tfoot th {
		font-size: var(--type-label);
		white-space: nowrap;
	}

	tbody td,
	tfoot td {
		font-size: var(--type-lead);
	}

	tfoot td,
	tfoot th {
		border-top: var(--rule-light) solid var(--ink);
	}

	a {
		padding: var(--space-2) 0;
		color: var(--ink);
		font-weight: 700;
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}

	a:hover {
		color: var(--ink-hover);
	}

	a[aria-current] {
		padding: 0.1em 0.4em 0.2em;
		background: var(--ink);
		color: var(--paper);
		text-decoration: none;
	}

	a:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}
</style>
