<script lang="ts">
	import CountLink, { type Count } from './Count.svelte';
	import Mark, { type Standing } from './Mark.svelte';

	interface Row {
		name: string;
		/** Whose mark is said before the name, where it is one. */
		standing?: Standing;
		/** Set in under the row above, which counts it too. */
		part?: boolean;
		counts: Count[];
	}

	interface Props {
		label: string;
		/** Each opens the list of everything its column counts, where there is one. */
		columns: { name: string; href?: string }[];
		/** In groups, a rule between them. */
		groups: Row[][];
		/** The list open beside the table, where there is one. */
		current?: string | undefined;
	}

	let { label, columns, groups, current }: Props = $props();
</script>

<table aria-label={label}>
	<thead>
		<tr>
			<td></td>
			{#each columns as { name, href } (name)}
				<th scope="col">
					{#if href === undefined}
						{name}
					{:else}
						<a {href} aria-current={href === current ? 'page' : undefined}>{name}</a>
					{/if}
				</th>
			{/each}
		</tr>
	</thead>
	{#each groups as rows, n (n)}
		<tbody>
			{#each rows as row (row.name)}
				<tr>
					<th scope="row" class:part={row.part}>
						{#if row.standing !== undefined}<Mark standing={row.standing} />{/if}{row.name}
					</th>
					{#each row.counts as count, column (column)}
						<td><CountLink {...count} {current} /></td>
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
