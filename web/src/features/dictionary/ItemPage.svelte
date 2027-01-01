<script lang="ts">
	import type { Snippet } from 'svelte';

	import { answered } from '../../api/answered';
	import {
		dictionaryItem,
		NOT_TOLD,
		recordAll,
		type Added,
		type Item,
		type Payload
	} from '../../api/client';
	import type { MetIn } from '../../ui/address';
	import { back } from '../../ui/back';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import { keptPlace } from '../../ui/kept.svelte';
	import Key from '../../ui/Key.svelte';
	import Text from '../../ui/Text.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import ItemScreen from './Item.svelte';

	interface Props {
		id: string;
		page: Snippet<[Item, Snippet]>;
		/** The sentence of the learner's own that led here; null for a page opened from elsewhere. */
		met: MetIn | null;
	}

	let { id, page, met }: Props = $props();

	// Null where the Dictionary has no such item; undefined until the server has said.
	let found = $state<Item | null>();
	let noted = $state<string | null>(null);
	let clockAhead = $state(false);
	// What the learner says is kept one thing after another, each told on top of the one before.
	let saying = Promise.resolve();

	async function load(asked: string): Promise<void> {
		const item = await answered(dictionaryItem(asked));
		if (item !== undefined && asked === id) found = item;
	}

	$effect(() => {
		noted = null;
		clockAhead = false;
		void load(id);
	});

	keptPlace('item', () => found?.row.id === id);

	/** `said` is asked once everything before it is kept, of the item as it then is. */
	function say(said: (item: Item) => Payload[], note: string | null): void {
		saying = saying.then(async () => {
			const payloads = found == null ? [] : said(found);
			if (payloads.length === 0) return;
			const kept = await answered(recordAll(payloads));
			if (kept === undefined) return;
			clockAhead = kept.length === 0;
			noted = clockAhead ? null : note;
			await load(id);
		});
	}

	/** A failed answer to each card that held it, with no sentence, so that it comes in today's
	 * reviews. */
	const failed = (item: Item): Payload[] =>
		item.stands.forgotten_by.map((card) => {
			return { kind: 'reviewed', card, passed: false, method: 'self', answer: null, passage: null };
		});

	/** Learn this: the word comes first among the next day's new words, as it is spelled in the
	 * sentence that led here, or as it is listed (009). */
	function chosen(item: Item): Payload[] {
		if (item.kind !== 'word') return [];
		const { written } = item.row;
		const listed = item.item.spellings.includes(written) ? written : null;
		const spelling = met === null ? listed : met.spelling;
		return [{ kind: 'chosen', item: id, passage: null, spelling, sentence: met?.sentence ?? null }];
	}

	/** Everything that is now said of a word the learner chose. */
	function told(item: Item, change: Partial<Added>): Payload[] {
		if (item.kind !== 'word' || item.added === null) return [];
		const { passage, spelling, sentence, meaning, source } = { ...item.added, ...change };
		return [{ kind: 'chosen', item: id, passage, spelling, sentence, meaning, source }];
	}

	const leave = (): void => back('/dictionary');
</script>

{#if found === null}
	<Band title="Dictionary" />
	<Content>
		<Text>There is no such word or grammar point here.</Text>
		{#snippet actions()}<Key shortcut="Escape" onpress={leave}>Back</Key>{/snippet}
	</Content>
{:else if found !== undefined}
	{@const item = found}
	<ItemScreen
		found={item}
		{page}
		{noted}
		{clockAhead}
		onback={leave}
		onforgot={() => say(failed, 'Noted.')}
		onlearn={() => say(chosen, null)}
		onleave={() => say(() => [{ kind: 'unchosen', item: id }], null)}
		onknow={() =>
			say(
				() => [{ kind: 'marked', item: id, status: 'known', reason: 'hand', spelling: NOT_TOLD }],
				'Marked as known.'
			)}
		ontell={(change) => say((now) => told(now, change), null)}
	/>
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
