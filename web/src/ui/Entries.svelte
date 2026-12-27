<script lang="ts">
	import Mark, { type Standing } from './Mark.svelte';

	interface Entry {
		id: string;
		href: string;
		/** Left out in a list of one standing. */
		standing?: Standing | undefined;
		written: string | null;
		reading?: string | null;
		means: string;
		note?: string | undefined;
	}

	interface Props {
		entries: Entry[];
		/** Words in a column of their own, with what they mean beside them; or a form with its
		 * name after it. */
		set: 'words' | 'forms';
		/** Whether what words mean waits for a tap. */
		covered?: boolean;
		/** In two columns where the screen is wide. */
		columns?: boolean;
	}

	let { entries, set, covered = false, columns = false }: Props = $props();

	let uncovered = $state<string[]>([]);
	const hidden = (id: string): boolean => covered && !uncovered.includes(id);
</script>

{#snippet row(entry: Entry)}
	{#if entry.standing !== undefined}<Mark standing={entry.standing} />{/if}
	<span class="entry">
		{#if entry.written !== null}<span class="written" lang="ja">{entry.written}</span>{/if}
		<span class="said" class:cover={hidden(entry.id)}>
			{#if !hidden(entry.id)}
				{#if entry.reading}<span class="reading" lang="ja">{entry.reading}</span>{/if}
				{entry.means}
			{/if}
		</span>
	</span>
	{#if entry.note !== undefined}<span class="note">{entry.note}</span>{/if}
{/snippet}

<ul class={set} class:columns>
	{#each entries as entry (entry.id)}
		<li>
			{#if hidden(entry.id)}
				<button type="button" onclick={() => uncovered.push(entry.id)}>{@render row(entry)}</button>
			{:else}
				<a href={entry.href}>{@render row(entry)}</a>
			{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		width: 100%;
		margin: 0;
		padding: 0;
		list-style: none;
	}

	.columns {
		columns: 2;
		column-gap: var(--space-5);
	}

	li {
		break-inside: avoid;
	}

	a,
	button {
		display: flex;
		align-items: baseline;
		gap: var(--space-2);
		box-sizing: border-box;
		width: 100%;
		min-height: var(--tap-height);
		padding: var(--space-2) 0;
		border: 0;
		background: none;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-body);
		line-height: 1.3;
		text-align: left;
		text-decoration: none;
		cursor: pointer;
	}

	a:hover,
	button:hover {
		background: var(--paper-hover);
	}

	a:focus-visible,
	button:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	.entry {
		flex: 1;
		min-width: 0;
	}

	.words .entry {
		display: grid;
		grid-template-columns: var(--word-column) minmax(0, 1fr);
		gap: var(--space-3);
		align-items: baseline;
	}

	.written {
		font-family: var(--mincho);
		font-size: var(--type-lead);
		line-height: 1.2;
	}

	/* A name with no room beside its form goes under it whole. */
	.forms .said {
		display: inline-block;
	}

	.forms .written {
		margin-right: var(--space-2);
	}

	.reading {
		display: block;
		font-family: var(--mincho);
		font-size: var(--type-small);
	}

	/* A line left blank, as on a page to fill in. */
	.cover {
		align-self: stretch;
		border-bottom: var(--rule-hair) solid var(--ink-boundary);
	}

	.note {
		flex: none;
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	@media (max-width: 640px) {
		.columns {
			columns: auto;
		}
	}
</style>
