<script lang="ts">
	import Bilingual from './Bilingual.svelte';
	import Pitch from './Pitch.svelte';

	/** Something that is picked in place of what is right. */
	interface Picked {
		picked: string;
	}

	interface Card {
		key: string;
		/** Its page; none while opening it would answer a question still to come. */
		href?: string | undefined;
		/** Null where no one form writes it. */
		written: string | null;
		/** Null for a word written in kana, or where it is not to be said. */
		reading: string | null;
		accent: number | null;
		/** Null where it is not to be said. */
		means: string | null;
		/** The last answers, right or not, the newest last. */
		answers: boolean[];
		/** Why the last one failed. */
		why?: (string | Picked)[] | undefined;
		note?: string | undefined;
		/** Where the learner met it: their sentence, and what it is from. */
		met?: { sentence: string | null; source: string | null } | undefined;
	}

	let { cards }: { cards: Card[] } = $props();

	// More letters than fit on a card in the size of a word.
	const LONG = 7;

	const covered = $derived(cards.every((card) => card.means === null));

	function count(answers: boolean[]): string {
		const missed = answers.filter((right) => !right).length;
		const times = answers.length === 1 ? 'the one time' : `the last ${answers.length} times`;
		if (missed === 0) return `Right ${times}`;
		return answers.length === 1 ? `Missed ${times}` : `Missed ${missed} of ${times}`;
	}
</script>

{#snippet face(card: Card)}
	{#if card.reading !== null}
		<span class="read" lang="ja"><Pitch reading={card.reading} accent={card.accent} /></span>
	{/if}
	{#if card.written !== null}
		<span class="written" class:long={card.written.length > LONG} lang="ja">
			{#if card.reading === null}
				<Pitch reading={card.written} accent={card.accent} />
			{:else}{card.written}{/if}
		</span>
	{/if}
	{#if card.means !== null}<span class="means"><Bilingual text={card.means} /></span>{/if}
	{#if card.why !== undefined}
		<span class="why">
			{#each card.why as piece, n (n)}{#if typeof piece === 'string'}<Bilingual
						text={piece}
					/>{:else}<s><Bilingual text={piece.picked} /></s>{/if}{/each}
		</span>
	{/if}
	{#if card.met !== undefined}
		<span class="why">
			{#if card.met.sentence !== null}<span class="sentence" lang="ja">{card.met.sentence}</span>{/if}
			{card.met.source ?? ''}
		</span>
	{/if}
	{#if card.answers.length > 0 || card.note !== undefined}
		<span class="foot">
			{#if card.answers.length > 0}
				<span class="answers" role="img" aria-label={count(card.answers)}>
					{#each card.answers as right, n (n)}{#if right}○{:else}<i>×</i>{/if}{/each}
				</span>
			{/if}
			{#if card.note !== undefined}<span class="note">{card.note}</span>{/if}
		</span>
	{/if}
{/snippet}

<ul class:covered>
	{#each cards as card (card.key)}
		<li>
			{#if card.href === undefined}
				<div>{@render face(card)}</div>
			{:else}
				<a href={card.href}>{@render face(card)}</a>
			{/if}
		</li>
	{/each}
</ul>

<style>
	ul {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(min(17rem, 100%), 1fr));
		gap: var(--space-3);
		width: 100%;
		margin: 0;
		padding: 0;
		list-style: none;
	}

	/* A word alone takes less room. */
	ul.covered {
		grid-template-columns: repeat(auto-fill, minmax(9.2rem, 1fr));
	}

	li {
		display: flex;
		min-width: 0;
	}

	li > * {
		display: flex;
		flex-direction: column;
		box-sizing: border-box;
		width: 100%;
		padding: var(--space-3);
		border: var(--rule-hair) solid var(--ink);
		color: var(--ink);
		text-decoration: none;
	}

	a:hover {
		background: var(--paper-hover);
	}

	a:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	.read {
		min-height: 1.5em;
		font-family: var(--mincho);
		font-size: var(--type-label);
		line-height: 1.5;
	}

	.written {
		font-family: var(--mincho);
		font-size: var(--type-kanji);
		line-height: 1.25;
	}

	.written.long {
		font-size: var(--type-lead);
		line-height: 1.8;
	}

	.covered .written {
		font-size: var(--type-title);
	}

	.means {
		margin-top: var(--space-1);
		line-height: 1.3;
	}

	.why {
		margin-top: var(--space-2);
		font-size: var(--type-small);
		line-height: 1.35;
	}

	.sentence {
		display: block;
		font-family: var(--mincho);
	}

	.foot {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		justify-content: space-between;
		gap: 0 var(--space-3);
		margin-top: auto;
		padding-top: var(--space-2);
	}

	.answers {
		font-family: var(--mincho);
		font-size: var(--type-answers);
		letter-spacing: 0.1em;
	}

	i,
	s {
		color: var(--spot);
		font-style: normal;
	}

	.note {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	@media (max-width: 640px) {
		.covered li > * {
			padding: var(--space-2);
		}

		.covered .answers {
			letter-spacing: 0.04em;
		}
	}
</style>
