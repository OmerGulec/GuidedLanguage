<script lang="ts">
	import type { Span, Unmet, Word } from '../../api/client';
	import { distinct } from '../../langs/ja/kana';
	import { itemHref } from '../../ui/address';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import UnmetWord from '../../ui/UnmetWord.svelte';
	import { type Items, shownItem } from './entry';

	interface Props {
		/** What a tap on any span of the text shows. */
		items: Items;
		/** The sentence the span is in. */
		text: string;
		span: Span;
		/** Whether the learner has said they did not get it. */
		missed: boolean;
		onmiss: () => void;
		/** What the entry offers for each item shown that the learner has not met. */
		unmet: Record<string, Unmet>;
		/** Whether the learner has just chosen to learn the word here, or taken that back; undefined
		 * where they did neither. */
		choice: boolean | undefined;
		/** Whether they said they know it. */
		known: boolean;
		onchoose: () => void;
		ontakeback: () => void;
		onknow: () => void;
		/** The English of the span's line in a text, shown on request; none until the text is
		 * translated. A sentence on its own shows its translation on the page instead. */
		translation?: string | null | undefined;
		onclose: () => void;
	}

	let {
		items,
		text,
		span,
		missed,
		onmiss,
		unmet,
		choice,
		known,
		onchoose,
		ontakeback,
		onknow,
		translation,
		onclose
	}: Props = $props();

	let translated = $state(false);

	const STATUS: Record<Span['status'], string> = {
		known: 'You know this.',
		new: 'You know this, but not firmly yet.',
		fading: 'You are starting to forget this.',
		partly: 'Here it may have a use you have not met yet.',
		unknown: 'Not known yet.'
	};

	// Some grammar counts as known from the start, which its entry does not say before its lesson.
	const LESSON_TO_COME = 'Not met yet. You get its lesson in Today, under New.';

	// A name in kana says how it is read; one with kanji needs its reading beside it.
	const KANJI = /[\u3400-\u4dbf\u4e00-\u9fff々]/;

	const views = $derived(span.items.flatMap((item) => items[item] ?? []));
	const written = $derived(text.slice(span.start, span.end));
	const item = $derived(shownItem(items, span));
	// Undefined for an item the learner has met.
	const offered = $derived.by(() => {
		const before = item === null ? undefined : unmet[item];
		return before === undefined || choice === undefined ? before : choice ? 'chosen' : 'learnable';
	});
	// Nothing else is known before it is met.
	const inLatin = $derived(offered !== undefined && span.status === 'known');

	/** The word as the dictionary lists it, in the spelling the passage uses where it can. */
	function listed(word: Word): string {
		if (span.spelling !== null) return span.spelling;
		if (word.readings.includes(written)) return written;
		return word.spellings[0] ?? word.readings[0] ?? written;
	}

	function readings(word: Word): string {
		const shown = listed(word);
		const read = distinct(word.readings);
		return read.length === 1 && read[0] === shown ? '' : read.join('、');
	}
</script>

<Stack gap="normal">
	{#if span.role === 'name'}
		<Stack gap="tight">
			<Label>Name</Label>
			<Text>
				<Japanese size="title">{written}</Japanese>
				{#if span.reading !== null && KANJI.test(written)}
					<Japanese size="lead">{span.reading}</Japanese>
				{/if}
			</Text>
			<Text>A person, a place or the like. Names count as known: there is nothing to learn.</Text>
		</Stack>
	{:else if views.length === 0}
		<Stack gap="tight">
			<Japanese size="title">{written}</Japanese>
			<Text>Grammar you have not met yet.</Text>
		</Stack>
	{:else}
		{#if views.length > 1}
			<Text>This form has more than one use. The ones you have met:</Text>
		{/if}
		{#each views as view (view.id)}
			{#if view.kind === 'word'}
				<Stack gap="tight">
					<Label>Word</Label>
					<Text>
						<Japanese size="title">{listed(view)}</Japanese>
						{#if readings(view) !== ''}<Japanese size="lead">{readings(view)}</Japanese>{/if}
					</Text>
					<Text>{view.meaning.join('; ')}</Text>
					<!-- A name or a word of this text alone, which the Dictionary does not list. -->
					{#if view.meaning.length > 0}
						<Link href={itemHref(view.id)} external>Its page</Link>
					{/if}
				</Stack>
			{:else}
				<Stack gap="tight">
					<Label>Grammar</Label>
					{#if view.written !== null}
						<Japanese size="title"><Printed {...view.written} /></Japanese>
					{/if}
					<Text bold><Printed {...view.name} /></Text>
					{#if view.key !== null}<Text><Printed {...view.key} /></Text>{/if}
					<Link href={itemHref(view.id)} external>Its page</Link>
				</Stack>
			{/if}
		{/each}
		{#if !known}<Text>{offered === 'grammar' ? LESSON_TO_COME : STATUS[span.status]}</Text>{/if}
		{#if item !== null && offered === undefined}
			{#if missed}
				<Text>Noted.</Text>
			{:else}
				<Link note="It comes back in your reviews soon." onpress={onmiss}>I didn't get this</Link>
			{/if}
		{:else if offered !== undefined && offered !== 'grammar'}
			{#if known}
				<Text>Marked as known. A review within three weeks will check it.</Text>
			{:else}
				<UnmetWord
					offered={inLatin ? 'latin' : offered}
					onlearn={onchoose}
					onleave={ontakeback}
					{onknow}
				/>
			{/if}
		{/if}
	{/if}
	{#if translated}
		<Text italic>{translation ?? 'This line is not translated yet.'}</Text>
	{:else if translation !== undefined}
		<Link shortcut="t" onpress={() => (translated = true)}>Translate the line</Link>
	{/if}
	<Link shortcut="Escape" onpress={onclose}>Close</Link>
</Stack>
