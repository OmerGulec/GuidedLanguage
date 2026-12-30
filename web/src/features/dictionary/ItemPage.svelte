<script lang="ts">
	import type { Snippet } from 'svelte';

	import { answered } from '../../api/answered';
	import { dictionaryItem, NOT_TOLD, recordAll, type Item, type Payload } from '../../api/client';
	import { back } from '../../ui/back';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Text from '../../ui/Text.svelte';
	import ItemScreen from './Item.svelte';
	import { keptPlace } from '../../ui/kept.svelte';

	interface Props {
		id: string;
		page: Snippet<[Item, Snippet]>;
	}

	let { id, page }: Props = $props();

	// Null where the Dictionary has no such item; undefined until the server has said.
	let found = $state<Item | null>();
	let noted = $state<string | null>(null);
	let clockAhead = $state(false);
	let busy = $state(false);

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

	async function say(payloads: Payload[], note: string | null): Promise<void> {
		if (busy) return;
		busy = true;
		const kept = await answered(recordAll(payloads));
		if (kept !== undefined) {
			clockAhead = kept.length === 0;
			noted = clockAhead ? null : note;
			await load(id);
		}
		busy = false;
	}

	/** A failed answer to each card that held it, with no sentence, so that it comes in today's
	 * reviews. */
	function forget(item: Item): Promise<void> {
		const failed = item.stands.forgotten_by.map((card): Payload => {
			return { kind: 'reviewed', card, passed: false, method: 'self', answer: null, passage: null };
		});
		return say(failed, 'Noted.');
	}

	/** Learn this: the word comes first among the next day's new words, with a sentence shown here
	 * (009). */
	function choose(item: Item): Promise<void> {
		const [example] = item.examples;
		if (example === undefined) throw new Error(`${id} is offered with no sentence to learn it from`);
		return say([{ kind: 'chosen', item: id, passage: example.passage.id }], null);
	}

	function know(): Promise<void> {
		return say(
			[{ kind: 'marked', item: id, status: 'known', reason: 'hand', spelling: NOT_TOLD }],
			'Marked as known.'
		);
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
		onforgot={() => forget(item)}
		onlearn={() => choose(item)}
		onknow={know}
	/>
{/if}
