<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import {
		nextReading,
		recordAll,
		saveSettings,
		settings,
		SIGNED_OUT,
		type Payload,
		type Reading,
		type Settings,
		type Span,
		type TextOffer,
		type TextView
	} from '../../api/client';
	import { enter } from '../../api/entrance';
	import Band from '../../ui/Band.svelte';
	import { Busy } from '../../ui/busy.svelte';
	import Content from '../../ui/Content.svelte';
	import Hint from '../../ui/Hint.svelte';
	import Key from '../../ui/Key.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Script from '../../ui/Script.svelte';
	import { fromItsStart, scrollDownTo } from '../../ui/scrolling';
	import { shortcut } from '../../ui/shortcut';
	import { cut } from '../../ui/spans';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import Asking from './Asking.svelte';
	import { type Items, shownItem } from './entry';
	import Lookup from './Lookup.svelte';

	// Lines shown above and below the stretch for context, fading out.
	const CONTEXT = 3;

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

	/** The lines of a text on the page, the last included: its stretch and the context around it. */
	function onPage(text: TextOffer): { first: number; last: number } {
		return {
			first: Math.max(0, text.stretch.first - CONTEXT),
			last: Math.min(text.text.lines.length - 1, text.stretch.last + CONTEXT)
		};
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
	const busy = new Busy();
	let picked = $state<Picked | null>(null);
	// The word the keyboard cursor is on (← and →); Enter there looks it up.
	let cursor = $state<Picked | null>(null);
	// Spans looked up or missed in what is shown, so each is recorded once.
	let looked = $state(new Set<string>());
	let missed = $state(new Set<string>());
	// Words chosen with Learn this in what is shown, or false for one taken back.
	let choices = $state(new Map<string, boolean>());
	// Words marked known in it.
	let knownWords = $state(new Set<string>());
	// Lines whose English is shown under them.
	let translated = $state(new Set<number>());
	// Once a text with questions is read, the one being asked; and the option picked for each.
	let asking = $state<number | null>(null);
	let picks = $state<Record<number, number>>({});
	// How the learner has the page set, word boundaries among it.
	let chosen = $state<Settings | null>(null);

	const offer = $derived(reading?.offer ?? null);
	const items = $derived<Items>(
		offer === null ? {} : offer.kind === 'text' ? offer.text.items : offer.passage.items
	);

	/** Every word on the page in reading order, as the keyboard cursor moves through them. */
	const words = $derived.by((): Picked[] => {
		if (offer === null) return [];
		const page = offer.kind === 'text' ? onPage(offer) : { first: 0, last: 0 };
		const lines: { text: string; spans: Span[] }[] =
			offer.kind === 'sentence' ? [offer.passage] : offer.text.lines.slice(page.first, page.last + 1);
		return lines.flatMap((line, row) =>
			cut(line.text, line.spans).flatMap((piece) =>
				piece.span === null ? [] : [{ line: page.first + row, span: piece.span }]
			)
		);
	});

	async function load(wrong = false): Promise<void> {
		const found = await nextReading();
		if (found === SIGNED_OUT) {
			await enter();
			return;
		}
		reading = found;
		count(found.left);
		picked = null;
		cursor = null;
		hidden = wrong;
		looked = new Set();
		missed = new Set();
		choices = new Map();
		knownWords = new Set();
		translated = new Set();
		asking = null;
		picks = {};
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
		if (saved === SIGNED_OUT) await enter();
	}

	function count(now: number): void {
		finished = left > 0 && now === 0;
		left = now;
	}

	async function tell(payloads: Payload[]): Promise<void> {
		const outcome = await recordAll(payloads);
		if (outcome === SIGNED_OUT) {
			await enter();
			return;
		}
		const ahead = outcome.length === 0;
		// It is said at the top, and a text is read further down.
		if (ahead && !clockAhead) scrollDownTo(0);
		clockAhead = ahead;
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
			{
				kind: 'looked-up',
				item,
				passage: shown.passage,
				surface,
				context: shown.text,
				spelling: span.spelling
			}
		]);
	}

	function miss(line: number, span: Span): void {
		const shown = lineAt(line);
		if (shown === null || missed.has(where(line, span))) return;

		const item = shownItem(items, span);
		if (item === null) return;
		missed = new Set([...missed, where(line, span)]);
		const surface = shown.text.slice(span.start, span.end);
		void tell([
			{
				kind: 'missed',
				item,
				passage: shown.passage,
				surface,
				context: shown.text,
				spelling: span.spelling
			}
		]);
	}

	/** Learn this: the word comes first among the next day's new words, with this line (009). */
	function choose(line: number, span: Span): void {
		const shown = lineAt(line);
		const item = shownItem(items, span);
		if (shown === null || item === null || choices.get(item) === true) return;

		choices = new Map([...choices, [item, true]]);
		const { spelling } = span;
		void tell([{ kind: 'chosen', item, passage: shown.passage, spelling }]);
	}

	/** Don't learn this, before the word was ever asked. */
	function takeBack(span: Span): void {
		const item = shownItem(items, span);
		if (item === null) return;

		choices = new Map([...choices, [item, false]]);
		void tell([{ kind: 'unchosen', item }]);
	}

	/** I know this: the word is marked known, to be checked by a review (014). */
	function know(span: Span): void {
		const item = shownItem(items, span);
		if (item === null || knownWords.has(item)) return;

		knownWords = new Set([...knownWords, item]);
		void tell([
			{ kind: 'marked', item, status: 'known', reason: 'hand', spelling: span.spelling }
		]);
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

	/** Whether a word is in what is read, not the context around it. */
	const inStretch = (word: Picked): boolean =>
		offer?.kind !== 'text' ||
		(word.line >= offer.stretch.first && word.line <= offer.stretch.last);

	/** Moves the cursor a word on or back; on none, from the first or last word read. */
	function move(step: 1 | -1): void {
		const at = words.findIndex(
			(word) => word.line === cursor?.line && word.span.start === cursor.span.start
		);
		const next =
			at === -1 ? (step === 1 ? words.findIndex(inStretch) : words.findLastIndex(inStretch)) : at + step;
		cursor = words[Math.min(Math.max(next, 0), words.length - 1)] ?? null;
	}

	/** Esc closes the entry and leaves the words, so Enter is the page's key again. */
	function leave(): void {
		picked = null;
		cursor = null;
	}

	const keys = [
		shortcut('ArrowRight', () => move(1), { repeats: true }),
		shortcut('ArrowLeft', () => move(-1), { repeats: true }),
		shortcut('Escape', leave)
	];

	function translate(line: number): void {
		const shown = new Set(translated);
		if (!shown.delete(line)) shown.add(line);
		translated = shown;
	}

	/** Done: the stretch is recorded as read in its text, the context around it is not, and the
	 * questions written for the text are asked. */
	async function read(text: TextOffer): Promise<void> {
		const { first, last } = text.stretch;
		await busy.during(async () => {
			await tell(
				text.text.lines.slice(first, last + 1).map((line) => ({
					kind: 'read',
					passage: line.passage,
					modality: 'reading',
					text: text.text.id
				}))
			);
			if ((text.questions?.questions.length ?? 0) > 0) {
				picked = null;
				cursor = null;
				asking = 0;
			} else {
				await load();
			}
		});
	}

	/** The first pick is the answer, kept as an exercise: a wrong one names the items misread, a
	 * right one those it held. */
	function answer(text: TextOffer, number: number, option: number): void {
		const question = text.questions?.questions[number];
		const line = question === undefined ? undefined : text.text.lines[question.lines[0] ?? -1];
		if (question === undefined || line === undefined || number in picks) return;

		picks = { ...picks, [number]: option };
		const passed = option === question.answer;
		const misread = Object.values(question.misreadings);
		const items = passed
			? [...new Set(misread.flatMap((m) => m.items))]
			: (question.misreadings[String(option)]?.items ?? []);
		void tell([
			{
				kind: 'exercised',
				exercise: 'question',
				passage: line.passage,
				passed,
				items,
				answer: `${question.prompt} → ${question.options[option] ?? ''}`
			}
		]);
	}

	async function nextQuestion(text: TextOffer): Promise<void> {
		const count = text.questions?.questions.length ?? 0;
		if (asking !== null && asking < count - 1) {
			asking += 1;
			return;
		}
		await busy.during(load);
	}

	async function skip(text: TextOffer): Promise<void> {
		await busy.during(async () => {
			await tell([{ kind: 'skipped', text: text.text.id, reason: 'another' }]);
			await load();
		});
	}

	/** This reads wrong: hidden from this learner for good, and listed for the next cleaning of
	 * its source (`docs/reading.md`). */
	async function readsWrong(text: TextOffer): Promise<void> {
		await busy.during(async () => {
			await tell([{ kind: 'skipped', text: text.text.id, reason: 'reads-wrong' }]);
			await load(true);
		});
	}

	async function done(passage: string): Promise<void> {
		await busy.during(async () => {
			await tell([{ kind: 'read', passage, modality: 'reading' }]);
			await load();
		});
	}
</script>

{#snippet entry()}
	{#if picked !== null}
		{@const { line, span } = picked}
		{@const shown = lineAt(line)}
		{#if shown !== null}
			{#key where(line, span)}
				<div {@attach fromItsStart}>
					<Lookup
						{items}
						text={shown.text}
						{span}
						missed={missed.has(where(line, span))}
						onmiss={() => miss(line, span)}
						unmet={reading?.unmet ?? {}}
						choice={span.items.map((item) => choices.get(item)).find((made) => made !== undefined)}
						known={span.items.some((item) => knownWords.has(item))}
						onchoose={() => choose(line, span)}
						ontakeback={() => takeBack(span)}
						onknow={() => know(span)}
						translation={offer?.kind === 'text'
							? (offer.text.lines[line]?.translation ?? null)
							: undefined}
						onclose={leave}
					/>
				</div>
			{/key}
		{/if}
	{:else if offer !== null && asking === null}
		<Hint>
			Click a word, or move to one with <kbd>←</kbd> and <kbd>→</kbd> and press
			<kbd>enter</kbd>, to see what it is.
		</Hint>
	{/if}
{/snippet}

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
				{@const page = onPage(shown)}
				<Stack gap="tight">
					<Link href={text.source.link} external>From {text.source.name}</Link>
					<Text size="small">{described(text)}</Text>
					{@render wordBoundaries()}
					<Link
						note="For broken Japanese. It hides this text for good and lists it to be checked."
						disabled={busy.now}
						onpress={() => readsWrong(shown)}>This reads wrong</Link
					>
				</Stack>
				<!-- A new script for each text, so that each opens on its own stretch. -->
				{#key text.id}
					<Script
						speakers={text.lines.slice(page.first, page.last + 1).map((line) => line.speaker)}
						focus={{ first: stretch.first - page.first, last: stretch.last - page.first }}
						fade={CONTEXT}
						fromTop={finished || hidden}
						onmargin={(row) => translate(page.first + row)}
					>
						{#snippet line(row)}
							{@const number = page.first + row}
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
				{/key}
			{/if}
		</Stack>

		{#snippet aside()}
			{#if offer?.kind === 'text' && offer.questions}
				{@const shown = offer}
				{@const asked = offer.questions}
				<Stack gap="loose">
					{#if asking === null}
						<Stack gap="tight">
							<Text size="small">{asked.setup}</Text>
							<Label>Find out</Label>
							<Text>{asked.questions[0]?.prompt}</Text>
						</Stack>
					{:else}
						{@const number = asking}
						{@const question = asked.questions[number]}
						{#if question !== undefined}
							{#key number}
								<Asking
									{question}
									number={number + 1}
									count={asked.questions.length}
									picked={picks[number]}
									onpick={(option) => answer(shown, number, option)}
								/>
							{/key}
						{/if}
					{/if}
					{@render entry()}
				</Stack>
			{:else}
				{@render entry()}
			{/if}
		{/snippet}

		{#snippet actions()}
			{#if offer === null}
				<Key shortcut="Enter" onpress={() => goto('/')}>Today</Key>
			{:else if offer.kind === 'sentence'}
				{@const passage = offer.passage}
				<Key shortcut="Enter" disabled={busy.now} onpress={() => done(passage.id)}>Done</Key>
			{:else}
				{@const shown = offer}
				{#if asking === null}
					<Key shortcut="Enter" disabled={busy.now} onpress={() => read(shown)}>Done</Key>
					<Link note="It won't come back." disabled={busy.now} onpress={() => skip(shown)}
						>Skip this chat</Link
					>
				{:else}
					{@const last = asking === (shown.questions?.questions.length ?? 0) - 1}
					<Key
						shortcut="Enter"
						disabled={busy.now || !(asking in picks)}
						onpress={() => nextQuestion(shown)}>{last ? 'Next chat' : 'Next question'}</Key
					>
				{/if}
			{/if}
			{#if busy.now}<Waiting overKeys>Finding what to read next…</Waiting>{/if}
		{/snippet}
	</Content>
{:else}
	<Content><Waiting>Finding something to read…</Waiting></Content>
{/if}
