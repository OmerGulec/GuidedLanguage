<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import {
		nextReading,
		recordAll,
		saveSettings,
		settings,
		SIGNED_OUT,
		today,
		type Payload,
		type Reading,
		type Settings,
		type Span,
		type TextOffer,
		type TextView
	} from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Hint from '../../ui/Hint.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Script from '../../ui/Script.svelte';
	import { shortcut } from '../../ui/shortcut';
	import { cut } from '../../ui/spans';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { type Items, shownItem } from './entry';
	import Lookup from './Lookup.svelte';

	const REGISTERS: Record<NonNullable<TextView['register']>, string> = {
		casual: 'casual',
		polite: 'polite',
		mixed: 'casual and polite'
	};

	/** The source line after the source's name: when the text was written, how polite it is, how
	 * long and under what licence, leaving out what its source does not record. */
	function described(text: TextView): string {
		const written =
			text.written === null
				? null
				: new Date(text.written).toLocaleDateString('en-GB', {
						month: 'long',
						year: 'numeric',
						timeZone: 'UTC'
					});
		const register = text.register === null ? null : REGISTERS[text.register];
		const line = [written, register, `${text.lines.length} lines`, text.source.license]
			.filter((part) => part !== null)
			.join(' · ');
		return line.charAt(0).toUpperCase() + line.slice(1);
	}

	/** A span tapped, in the line of the text it is in; a sentence on its own is line 0. */
	interface Picked {
		line: number;
		span: Span;
	}

	let reading = $state<Reading | null>(null);
	// Words left in the day's reading.
	let left = $state(0);
	// Whether the day's reading has just been read to its end.
	let finished = $state(false);
	// Whether the text before this one was hidden as reading wrong.
	let hidden = $state(false);
	let clockAhead = $state(false);
	let busy = $state(false);
	let picked = $state<Picked | null>(null);
	// The word the keyboard cursor is on (← and →); Enter there looks it up.
	let cursor = $state<Picked | null>(null);
	// Spans looked up or missed in what is shown, so each is recorded once.
	let looked = $state(new Set<string>());
	let missed = $state(new Set<string>());
	// Words chosen with Learn this or marked known in what is shown.
	let chosenWords = $state(new Set<string>());
	let knownWords = $state(new Set<string>());
	// A text's lines shown so far, the last included, and those already recorded as read.
	let end = $state(0);
	let recorded = $state(-1);
	// Lines whose English is shown under them.
	let translated = $state(new Set<number>());
	// How the learner has the page set, word boundaries among it.
	let chosen = $state<Settings | null>(null);

	const offer = $derived(reading?.offer ?? null);
	const items = $derived<Items>(
		offer === null ? {} : offer.kind === 'text' ? offer.text.items : offer.passage.items
	);

	/** Every word on the page in reading order, as the keyboard cursor moves through them. */
	const words = $derived.by((): Picked[] => {
		if (offer === null) return [];
		const lines =
			offer.kind === 'sentence'
				? [{ number: 0, line: offer.passage }]
				: offer.text.lines
						.slice(offer.start, end + 1)
						.map((line, row) => ({ number: offer.start + row, line }));
		return lines.flatMap(({ number, line }) =>
			cut(line.text, line.spans).flatMap((piece) =>
				piece.span === null ? [] : [{ line: number, span: piece.span }]
			)
		);
	});

	async function load(): Promise<void> {
		const found = await nextReading();
		if (found === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		reading = found;
		count(found.left);
		const shown = found.offer;
		end = shown?.kind === 'text' ? shown.stretch.last : 0;
		recorded = shown?.kind === 'text' ? shown.start - 1 : -1;
		picked = null;
		cursor = null;
		hidden = false;
		looked = new Set();
		missed = new Set();
		chosenWords = new Set();
		knownWords = new Set();
		translated = new Set();
	}

	onMount(async () => {
		await load();
		const found = await settings();
		if (found === SIGNED_OUT) return;
		chosen = found;
	});

	async function toggleBoundaries(now: Settings): Promise<void> {
		chosen = { ...now, boundaries: !now.boundaries };
		const saved = await saveSettings(chosen);
		if (saved === SIGNED_OUT) await goto('/sign-in');
	}

	function count(now: number): void {
		finished = left > 0 && now === 0;
		left = now;
	}

	async function recount(): Promise<void> {
		const counted = await today();
		if (counted === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		count(counted.reading);
	}

	async function tell(payloads: Payload[]): Promise<void> {
		const outcome = await recordAll(payloads);
		if (outcome === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		clockAhead = outcome.length === 0;
	}

	/** The passage and sentence of a line of what is shown. */
	function lineAt(line: number): { passage: string; text: string } | null {
		if (offer === null) return null;
		if (offer.kind === 'sentence') return { passage: offer.passage.id, text: offer.passage.text };
		return offer.text.lines[line] ?? null;
	}

	const where = (line: number, span: Span): string => `${line}:${span.start}:${span.end}`;

	/** A tap is a lookup, whether or not the reading was shown (v1, Library). */
	function pick(line: number, span: Span): void {
		picked = { line, span };
		cursor = picked;
		const shown = lineAt(line);
		if (shown === null || looked.has(where(line, span))) return;

		looked = new Set([...looked, where(line, span)]);
		const item = shownItem(items, span);
		if (item === null) return;
		const surface = shown.text.slice(span.start, span.end);
		void tell([
			{ kind: 'looked-up', item, passage: shown.passage, surface, context: shown.text }
		]);
	}

	function miss(line: number, span: Span): void {
		const shown = lineAt(line);
		if (shown === null || missed.has(where(line, span))) return;

		const item = shownItem(items, span);
		if (item === null) return;
		missed = new Set([...missed, where(line, span)]);
		const surface = shown.text.slice(span.start, span.end);
		void tell([{ kind: 'missed', item, passage: shown.passage, surface, context: shown.text }]);
	}

	/** Learn this: the word comes first among the next day's new words, with this line (009). */
	function choose(line: number, span: Span): void {
		const shown = lineAt(line);
		const item = shownItem(items, span);
		if (shown === null || item === null || chosenWords.has(item)) return;

		chosenWords = new Set([...chosenWords, item]);
		void tell([{ kind: 'chosen', item, passage: shown.passage }]);
	}

	/** I know this: the word is marked known, to be checked by a review (014). */
	function know(span: Span): void {
		const item = shownItem(items, span);
		if (item === null || knownWords.has(item)) return;

		knownWords = new Set([...knownWords, item]);
		void tell([{ kind: 'marked', item, status: 'known' }]);
	}

	/** Spans with a word just marked known drawn as known, as the server will next show it. */
	function inked(spans: Span[]): Span[] {
		return spans.map((span) =>
			span.items.length > 0 && span.items.every((item) => knownWords.has(item))
				? { ...span, status: 'known' }
				: span
		);
	}

	const pickedIn = (line: number): Span | null => (picked?.line === line ? picked.span : null);
	const cursorIn = (line: number): Span | null => (cursor?.line === line ? cursor.span : null);

	/** Moves the cursor a word on or back, from the first or last word when it is on none. */
	function move(step: 1 | -1): void {
		const at = words.findIndex(
			(word) => word.line === cursor?.line && word.span.start === cursor.span.start
		);
		const next = at === -1 ? (step === 1 ? 0 : words.length - 1) : at + step;
		cursor = words[Math.min(Math.max(next, 0), words.length - 1)] ?? null;
	}

	/** Esc closes the entry and leaves the words, so Enter is the page's key again. */
	function leave(): void {
		picked = null;
		cursor = null;
	}

	const keys = [
		shortcut('ArrowRight', () => move(1), true),
		shortcut('ArrowLeft', () => move(-1), true),
		shortcut('Escape', leave)
	];

	function translate(line: number): void {
		const shown = new Set(translated);
		if (!shown.delete(line)) shown.add(line);
		translated = shown;
	}

	/** The lines shown and not yet recorded, recorded as read in their text. */
	async function readShown(text: TextOffer): Promise<void> {
		const lines = text.text.lines.slice(recorded + 1, end + 1);
		await tell(
			lines.map((line) => ({
				kind: 'read',
				passage: line.passage,
				modality: 'reading',
				text: text.text.id
			}))
		);
		recorded = end;
	}

	async function readOn(text: TextOffer): Promise<void> {
		busy = true;
		await readShown(text);
		end = text.text.lines.length - 1;
		await recount();
		busy = false;
	}

	async function nextText(text: TextOffer): Promise<void> {
		busy = true;
		await readShown(text);
		await load();
		busy = false;
	}

	async function anotherText(text: TextOffer): Promise<void> {
		busy = true;
		await tell([{ kind: 'skipped', text: text.text.id, reason: 'another' }]);
		await load();
		busy = false;
	}

	/** This reads wrong: hidden from this learner for good, and listed for the next cleaning of
	 * its source (`docs/reading.md`). */
	async function readsWrong(text: TextOffer): Promise<void> {
		busy = true;
		await tell([{ kind: 'skipped', text: text.text.id, reason: 'reads-wrong' }]);
		await load();
		hidden = true;
		busy = false;
	}

	async function done(passage: string): Promise<void> {
		busy = true;
		await tell([{ kind: 'read', passage, modality: 'reading' }]);
		await load();
		busy = false;
	}
</script>

{#snippet wordBoundaries()}
	{#if chosen !== null}
		{@const now = chosen}
		<Link shortcut="b" onpress={() => toggleBoundaries(now)}>
			{now.boundaries ? 'Hide' : 'Show'} word boundaries
		</Link>
	{/if}
{/snippet}

<svelte:window onkeydown={(event) => keys.forEach((key) => key(event))} />

<Band
	title="Library"
	note={left === 0 ? undefined : `${left} ${left === 1 ? 'word' : 'words'} left today`}
/>

{#if reading !== null}
	<Content>
		<Stack gap="loose">
			{#if clockAhead}
				<Notice>This device's clock is ahead of the server's, so what you did was not kept.</Notice>
			{/if}
			{#if finished}
				<Text>That was the day's reading. Read on as long as you like.</Text>
			{/if}
			{#if hidden}
				<Text>
					That text will not be shown to you again. It is listed to be checked when its source
					is next cleaned.
				</Text>
			{/if}

			{#if offer === null}
				<Text size="lead">You have read everything in the library.</Text>
			{:else if offer.kind === 'sentence'}
				{@const passage = offer.passage}
				<Passage
					text={passage.text}
					ruby={passage.ruby}
					taps={inked(passage.spans)}
					picked={pickedIn(0)}
					onpick={(tap) => pick(0, tap)}
					cursor={cursorIn(0)}
					boundaries={chosen?.boundaries ?? false}
					colour={chosen?.colour ?? 'role'}
				/>
				<Stack gap="tight">
					{#if translated.has(0)}
						<Text italic size="lead">{passage.translation}</Text>
					{:else}
						<Link shortcut="t" onpress={() => translate(0)}>Show translation</Link>
					{/if}
					{@render wordBoundaries()}
					<Link href={passage.source.link} external>From {passage.source.name}</Link>
				</Stack>
			{:else}
				{@const shown = offer}
				{@const text = shown.text}
				{@const stretch = shown.stretch}
				<Stack gap="tight">
					<Link href={text.source.link} external>From {text.source.name}</Link>
					<Text size="small">{described(text)}</Text>
					{@render wordBoundaries()}
					<Link onpress={() => readsWrong(shown)}>This reads wrong</Link>
				</Stack>
				<Script
					speakers={text.lines.slice(shown.start, end + 1).map((line) => line.speaker)}
					measure={{
						first: stretch.first - shown.start,
						last: stretch.last - shown.start,
						label: `${stretch.last - stretch.first + 1} in a row`
					}}
					onmargin={(row) => translate(shown.start + row)}
				>
					{#snippet line(row)}
						{@const number = shown.start + row}
						{@const at = text.lines[number]}
						{#if at !== undefined}
							<Passage
								size="line"
								text={at.text}
								ruby={at.ruby}
								taps={inked(at.spans)}
								picked={pickedIn(number)}
								onpick={(tap) => pick(number, tap)}
								cursor={cursorIn(number)}
								boundaries={chosen?.boundaries ?? false}
								colour={chosen?.colour ?? 'role'}
							/>
							{#if translated.has(number)}
								<Text italic>{at.translation ?? 'This line is not translated yet.'}</Text>
							{/if}
						{/if}
					{/snippet}
				</Script>
			{/if}
		</Stack>

		{#snippet aside()}
			{#if picked !== null}
				{@const { line, span } = picked}
				{@const shown = lineAt(line)}
				{#if shown !== null}
					{#key where(line, span)}
						<Lookup
							{items}
							text={shown.text}
							{span}
							missed={missed.has(where(line, span))}
							onmiss={() => miss(line, span)}
							unmet={reading?.unmet ?? {}}
							chosen={span.items.some((item) => chosenWords.has(item))}
							known={span.items.some((item) => knownWords.has(item))}
							onchoose={() => choose(line, span)}
							onknow={() => know(span)}
							translation={offer?.kind === 'text'
								? (offer.text.lines[line]?.translation ?? null)
								: undefined}
							onclose={leave}
						/>
					{/key}
				{/if}
			{:else if offer !== null}
				<Hint>
					Click a word, or move to one with <kbd>←</kbd> and <kbd>→</kbd> and press
					<kbd>enter</kbd>, to see what it is.
				</Hint>
			{/if}
		{/snippet}

		{#snippet actions()}
			{#if offer === null}
				<Key shortcut="Enter" onpress={() => goto('/')}>Today</Key>
			{:else if offer.kind === 'sentence'}
				{@const passage = offer.passage}
				<Key shortcut="Enter" disabled={busy} onpress={() => done(passage.id)}>Done</Key>
			{:else}
				{@const shown = offer}
				{#if end < shown.text.lines.length - 1}
					<Key shortcut="Enter" disabled={busy} onpress={() => readOn(shown)}>Read on</Key>
				{:else}
					<Key shortcut="Enter" disabled={busy} onpress={() => nextText(shown)}>Next text</Key>
				{/if}
				{#if recorded < shown.start}
					<Link onpress={() => anotherText(shown)}>Another text</Link>
				{/if}
			{/if}
		{/snippet}
	</Content>
{/if}
