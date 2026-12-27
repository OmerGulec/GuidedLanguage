<script lang="ts">
	import Mark, { type Standing } from './Mark.svelte';

	interface Entry {
		id: string;
		href: string;
		/** Null where nothing is ever asked. */
		standing: Standing | null;
		/** Null where no one form writes it; what it means then stands alone. */
		written: string | null;
		reading: string | null;
		means: string;
		note?: string | undefined;
	}

	interface Props {
		entries: Entry[];
		/** Words in a column of their own, with what they mean beside them; or a form with its
		 * name after it. */
		set: 'words' | 'forms';
		/** Two to a line where the screen is wide, read across. */
		pairs?: boolean;
	}

	let { entries, set, pairs = false }: Props = $props();
</script>

<ul class={set} class:pairs>
	{#each entries as entry (entry.id)}
		<li>
			<a href={entry.href}>
				<Mark standing={entry.standing} />
				<span class="entry">
					{#if entry.written === null}
						<span class="opens">{entry.means}</span>
					{:else}
						<span class="written opens" lang="ja">{entry.written}</span>
						<span class="said">
							{#if entry.reading !== null}<span class="reading" lang="ja">{entry.reading}</span>{/if}
							{entry.means}
						</span>
					{/if}
				</span>
				{#if entry.note !== undefined}<span class="note">{entry.note}</span>{/if}
			</a>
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

	.pairs {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		column-gap: var(--space-5);
	}

	a {
		display: flex;
		align-items: baseline;
		gap: var(--space-2);
		box-sizing: border-box;
		width: 100%;
		min-height: var(--tap-height);
		padding: var(--space-2) 0;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-body);
		line-height: 1.3;
		text-decoration: none;
	}

	a:hover {
		background: var(--paper-hover);
	}

	a:focus-visible {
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

	.opens {
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}

	.note {
		flex: none;
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	@media (max-width: 640px) {
		.pairs {
			display: block;
		}
	}
</style>
