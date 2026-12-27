<script lang="ts">
	import Mark, { type Standing } from './Mark.svelte';

	interface Count {
		amount: number;
		/** The list of what is counted, opened by the number while it counts anything. */
		href: string;
	}

	interface Row {
		name: string;
		/** Whose mark is said before the name, set in under the sum it is part of; none for a sum. */
		standing?: Standing;
		counts: Count[];
	}

	interface Props {
		label: string;
		/** Each opens the list of everything its column counts. */
		columns: { name: string; href: string }[];
		/** In groups, a rule between them. */
		groups: Row[][];
		/** The list open beside the table, where there is one. */
		current?: string | undefined;
	}

	let { label, columns, groups, current }: Props = $props();
</script>

{#snippet open(href: string, said: string)}
	<a {href} aria-current={href === current ? 'page' : undefined}>{said}</a>
{/snippet}

<table aria-label={label}>
	<thead>
		<tr>
			<td></td>
			{#each columns as column (column.name)}
				<th scope="col">{@render open(column.href, column.name)}</th>
			{/each}
		</tr>
	</thead>
	{#each groups as rows, n (n)}
		<tbody>
			{#each rows as row (row.name)}
				<tr>
					<th scope="row" class:part={row.standing !== undefined}>
						{#if row.standing !== undefined}<Mark standing={row.standing} />{/if}{row.name}
					</th>
					{#each row.counts as count (count.href)}
						<td>
							{#if count.amount > 0}
								{@render open(count.href, count.amount.toLocaleString('en'))}
							{:else}0{/if}
						</td>
					{/each}
				</tr>
			{/each}
		</tbody>
	{/each}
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

	tbody th {
		font-size: var(--type-label);
		white-space: nowrap;
	}

	/* A row with a mark is part of the sum above it. */
	.part {
		padding-left: var(--space-4);
	}

	tbody td {
		font-size: var(--type-lead);
	}

	tbody + tbody tr:first-child > * {
		border-top: var(--rule-light) solid var(--ink);
	}

	a {
		padding: var(--space-2) 0;
		color: var(--ink);
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}

	tbody a {
		font-weight: 700;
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
