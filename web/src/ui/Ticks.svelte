<script lang="ts" module>
	export interface Tick {
		id: string;
		written: string;
		/** Null where that is how it is written. */
		reading: string | null;
		means: string;
		ticked: boolean;
		/** Why its tick stays as it is; null for one the learner can take off. */
		fixed: string | null;
	}

	export interface TickRow {
		/** What the words beside it are for: a line of the learner's list. */
		typed: string;
		words: Tick[];
	}
</script>

<script lang="ts">
	import Bilingual from './Bilingual.svelte';

	interface Props {
		rows: TickRow[];
		onturn: (id: string, ticked: boolean) => void;
	}

	/** Words to tick, each by itself, beside the line they were found for. */
	let { rows, onturn }: Props = $props();
</script>

<ul>
	{#each rows as row, n (n)}
		<li>
			<span class="typed" lang="ja">{row.typed}</span>
			<div role="group" aria-label={row.typed}>
				{#each row.words as word (word.id)}
					<label>
						<input
							type="checkbox"
							checked={word.ticked}
							disabled={word.fixed !== null}
							onchange={(event) => onturn(word.id, event.currentTarget.checked)}
						/>
						<span>
							<span class="written" lang="ja">{word.written}</span>
							{#if word.reading !== null && word.reading !== row.typed}
								<span class="reading" lang="ja">{word.reading}</span>
							{/if}
							<Bilingual text={word.means} />
							{#if word.fixed !== null}<small>{word.fixed}</small>{/if}
						</span>
					</label>
				{/each}
			</div>
		</li>
	{/each}
</ul>

<style>
	/* Two to a line where the screen is wide, read across. */
	ul {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		column-gap: var(--space-6);
		width: 100%;
		margin: 0;
		padding: 0;
		list-style: none;
	}

	li {
		display: grid;
		grid-template-columns: 6rem minmax(0, 1fr);
		gap: var(--space-2);
		align-items: start;
		padding: var(--space-1) 0;
		border-top: var(--rule-hair) solid var(--ink-faint);
	}

	.typed,
	.written {
		font-family: var(--mincho);
		font-size: var(--type-lead);
		line-height: 1.2;
	}

	.typed {
		padding-top: var(--space-2);
		overflow-wrap: anywhere;
	}

	label {
		display: flex;
		gap: var(--space-3);
		align-items: flex-start;
		box-sizing: border-box;
		min-height: var(--tap-height);
		padding: var(--space-2) 0;
		line-height: 1.3;
		cursor: pointer;
	}

	input {
		flex: none;
		width: 1.1rem;
		height: 1.1rem;
		margin: 0.3rem 0 0;
		accent-color: var(--ink);
		cursor: pointer;
	}

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	label:has(:disabled),
	input:disabled {
		cursor: default;
	}

	.written,
	.reading {
		margin-right: var(--space-2);
	}

	.reading {
		font-family: var(--mincho);
		font-size: var(--type-small);
	}

	small {
		display: block;
		font-size: var(--type-small);
	}

	@media (max-width: 640px) {
		ul {
			grid-template-columns: minmax(0, 1fr);
		}

		li {
			grid-template-columns: 5rem minmax(0, 1fr);
		}
	}
</style>
