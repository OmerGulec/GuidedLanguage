<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import {
		nextStep,
		NOT_TOLD,
		record,
		SIGNED_OUT,
		type Next,
		type Part,
		type Payload,
		type Step
	} from '../../api/client';
	import { enter } from '../../api/entrance';
	import { itemHref } from '../../ui/address';
	import Band from '../../ui/Band.svelte';
	import { Busy } from '../../ui/busy.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import OwnSentence from '../../ui/OwnSentence.svelte';
	import { scrollDownTo } from '../../ui/scrolling';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import CardFace from './CardFace.svelte';
	import ItemPage from './ItemPage.svelte';
	import { marks } from './marks';
	import NewWord from './NewWord.svelte';
	import Outcome from './Outcome.svelte';
	import { allRight, type Asked, shuffled } from './picking';
	import { Reading } from './reading.svelte';
	import ReadingOutcome from './ReadingOutcome.svelte';
	import ReadingQuestion from './ReadingQuestion.svelte';
	import TypedOutcome from './TypedOutcome.svelte';
	import { Typing } from './typing.svelte';
	import TypingQuestion from './TypingQuestion.svelte';
	import WordEntry from './WordEntry.svelte';
	import WordQuestion from './WordQuestion.svelte';
	import { DONE, stillLeft, TITLES } from './wording';

	type Card = Extract<Step, { kind: 'card' }>;

	interface Said {
		id: string;
		payload: Payload;
	}

	let { part }: { part: Part } = $props();

	let next = $state<Next | null>(null);
	let answered = $state(0);
	// A card's answer is on the screen.
	let shown = $state(false);
	// The questions of a card answered by picking; none for a card the learner marks themselves.
	let asked = $state<Asked[]>([]);
	let choosing = $state(false);
	let picked = $state<string[]>([]);
	// The word being typed into its sentence, or how a word is read; null for any other card.
	let typing = $state.raw<Typing | Reading | null>(null);
	// Read right, a word's meaning is left for the learner to mark.
	const half = $derived(typing instanceof Reading && typing.right);
	// A card with nothing to pick or type is right or not by the learner's own word.
	const right = $derived(typing?.right ?? allRight(asked, picked));
	// Something is answered on the card on the screen, which Undo takes back before the last card.
	const begun = $derived(shown || picked.length > 0 || (typing?.tries.length ?? 0) > 0);
	const busy = new Busy();
	let clockAhead = $state(false);
	// The last answer's event, which Undo retracts.
	let last = $state<string | null>(null);
	// The event the answer on the screen was kept as; null until it is.
	let kept = $state<string | null>(null);
	// Counts the steps begun, since an answer may be told of as kept when its step is gone.
	let begunSteps = 0;
	// A miss is sent once its answer is on the screen, since whoever leaves there has seen it, and
	// again by Continue where it was not kept.
	let miss = $state.raw<Said | null>(null);

	async function load(): Promise<void> {
		const found = await nextStep(part);
		if (found === SIGNED_OUT) {
			await enter();
			return;
		}
		next = found;
		begin(found.step);
	}

	/** A step with nothing answered on it yet, from its top. */
	function begin(step: Step): void {
		const card = step.kind === 'card' ? step : null;
		shown = false;
		asked = card === null ? [] : shuffled(card.picks);
		typing = card === null ? null : typed(card);
		choosing = false;
		picked = [];
		kept = null;
		miss = null;
		begunSteps += 1;
		scrollDownTo(0);
	}

	function typed(card: Card): Typing | Reading | null {
		switch (card.types) {
			case 'word':
				return new Typing(card.item.id);
			case 'reading':
				return new Reading(card.item.id, card.spelling ?? '');
			case null:
				return null;
		}
	}

	onMount(load);

	/** Sends what was answered; whether to go on, which nobody signed out can. */
	async function keep({ id, payload }: Said): Promise<boolean> {
		const on = begunSteps;
		const outcome = await record(payload, id);
		if (outcome === SIGNED_OUT) {
			await enter();
			return false;
		}
		clockAhead = outcome === 'clock ahead';
		if (!clockAhead && begunSteps === on) kept = id;
		return true;
	}

	/** Keeps the answer to this step and goes on to the next. */
	async function tell(said: Said): Promise<void> {
		await busy.during(async () => {
			if (kept === null && !(await keep(said))) return;
			const event = kept;
			await load();
			if (event === null) return;
			last = event;
			answered += 1;
		});
	}

	const answer = (payload: Payload): Promise<void> => tell({ id: crypto.randomUUID(), payload });

	/** I knew this, on a page not met before: a word in the spelling it shows, and a grammar point as
	 * in Lessons, so that its lesson has come. Either is checked within three weeks (014). */
	function known(page: Exclude<Step, { kind: 'card' | 'done' }>): Payload {
		const { item } = page;
		if (page.kind === 'page' || item.kind !== 'word') {
			return {
				kind: 'marked',
				item: item.id,
				status: 'known',
				reason: 'lesson',
				spelling: NOT_TOLD
			};
		}
		const spelling = item.spellings.includes(page.spelling) ? page.spelling : null;
		return { kind: 'marked', item: item.id, status: 'known', reason: 'hand', spelling };
	}

	function reviewed(card: Card, passed: boolean): Payload {
		// What was picked, a line for each question, so the words mixed up can be asked again; or
		// what was typed, a line for each try.
		const given = typing?.tries ?? picked;
		return {
			kind: 'reviewed',
			card: card.card,
			passed,
			method: typing !== null ? 'typed' : asked.length > 0 ? 'choice' : 'self',
			answer: given.length > 0 ? given.join('\n') : null,
			passage: card.passage?.id ?? null
		};
	}

	const mark = (card: Card, passed: boolean): Promise<void> => answer(reviewed(card, passed));

	/** On from an answer the app marked. */
	const goOn = (card: Card): Promise<void> => (miss === null ? mark(card, true) : tell(miss));

	async function check(): Promise<void> {
		const checked = typing;
		if (checked === null || busy.now) return;
		await busy.during(async () => {
			if ((await checked.check()) === SIGNED_OUT) await enter();
			else if (checked.over) reveal();
		});
	}

	function pick(choice: string): void {
		picked = [...picked, choice];
		if (picked.length === asked.length) reveal();
	}

	/** The answer opens at its top, wherever the choices were scrolled to. */
	function reveal(): void {
		shown = true;
		scrollDownTo(0);
		if (next?.step.kind !== 'card' || right) return;
		miss = { id: crypto.randomUUID(), payload: reviewed(next.step, false) };
		void keep(miss);
	}

	async function undo(): Promise<void> {
		await busy.during(async () => {
			if (begun && next !== null) {
				const { step } = next;
				if (miss !== null && !(await takenBack(miss))) return;
				begin(step);
				return;
			}
			if (last === null || !(await retract(last))) return;
			await load();
			last = null;
			answered -= 1;
		});
	}

	/** Takes back a miss, which has to have come before it can be. */
	async function takenBack(said: Said): Promise<boolean> {
		if (kept === null && !(await keep(said))) return false;
		return kept === null || (await retract(kept));
	}

	async function retract(event: string): Promise<boolean> {
		const outcome = await record({ kind: 'retracted', event });
		if (outcome === SIGNED_OUT) await enter();
		return outcome !== SIGNED_OUT;
	}

	function unhandled(step: never): never {
		throw new Error(`no screen for the step ${JSON.stringify(step)}`);
	}
</script>

{#snippet knew(page: Exclude<Step, { kind: 'card' | 'done' }>)}
	<Key quiet shortcut="k" disabled={busy.now} onpress={() => answer(known(page))}>I knew this</Key>
{/snippet}

<Band
	title={TITLES[part]}
	note={next === null || next.left === 0 ? undefined : stillLeft(part, next.left)}
	progress={next === null
		? undefined
		: { done: answered, total: answered + next.left, label: 'Done this session' }}
/>

{#if next !== null}
	{@const step = next.step}
	{@const marked = step.kind === 'card' && (typing !== null || asked.length > 0) ? step : null}
	{#snippet outcome()}
		{#if marked !== null && typing instanceof Reading}
			<ReadingOutcome card={marked} reading={typing} />
		{:else if marked !== null && typing !== null && !(typing instanceof Reading)}
			<TypedOutcome card={marked} {typing} />
		{:else if marked !== null}
			<Outcome card={marked} {asked} {picked} {right} />
		{/if}
	{/snippet}
	<Content heading={marked !== null && shown ? outcome : undefined}>
		<Stack gap="loose">
			{#if clockAhead}
				<Notice>This device's clock is ahead of the server's, so the answer was not kept.</Notice>
			{/if}

			{#if step.kind === 'card' && marked === null}
				<CardFace card={step} {shown} />
			{:else if step.kind === 'card' && step.item.kind === 'word' && shown}
				<WordEntry
					word={step.item}
					spelling={step.spelling ?? ''}
					passage={step.passage}
					marks={step.gap !== null
						? [step.gap]
						: step.passage === null
							? []
							: marks(step.passage, step.item.id)}
				>
					{#if step.met !== null}<OwnSentence {...step.met} />{/if}
				</WordEntry>
			{:else if step.kind === 'card' && typing instanceof Reading}
				<ReadingQuestion card={step} reading={typing} oncheck={check} />
			{:else if step.kind === 'card' && typing instanceof Typing}
				<TypingQuestion card={step} {typing} oncheck={check} />
			{:else if step.kind === 'card'}
				<WordQuestion card={step} {asked} {picked} open={choosing} onpick={pick} />
			{:else if step.kind === 'meeting'}
				<NewWord meeting={step} />
			{:else if step.kind === 'page'}
				<ItemPage page={step} />
			{:else if step.kind === 'done'}
				<Text size="lead">{DONE[part]}</Text>
			{:else}
				{unhandled(step)}
			{/if}
			{#if step.kind === 'card' && shown}
				<Link href={itemHref(step.item.id)} external>Its page</Link>
			{/if}
		</Stack>

		{#snippet actions()}
			{#if step.kind === 'card'}
				{#if shown && (marked === null || half)}
					<Key shortcut="p" disabled={busy.now} onpress={() => mark(step, true)}>Pass</Key>
					<Key quiet shortcut="f" disabled={busy.now} onpress={() => mark(step, false)}>Fail</Key>
				{:else if marked !== null && shown}
					<Key shortcut="Enter" disabled={busy.now} onpress={() => goOn(step)}>Continue</Key>
					{#if right && typing === null}
						<Key quiet shortcut="g" disabled={busy.now} onpress={() => mark(step, false)}>I guessed</Key>
					{/if}
				{:else if typing !== null}
					<Key shortcut="Enter" disabled={busy.now || typing.text === ''} onpress={check}>Check</Key>
					<Key quiet shortcut="Escape" inField disabled={busy.now} onpress={reveal}>I don't know</Key>
				{:else if marked !== null}
					{#if !choosing}
						<Key shortcut="Enter" onpress={() => (choosing = true)}>Show choices</Key>
					{/if}
					<Key quiet shortcut="d" onpress={reveal}>I don't know</Key>
				{:else}
					<Key shortcut="Enter" onpress={() => (shown = true)}>Show</Key>
				{/if}
			{:else if step.kind === 'meeting'}
				<Key
					shortcut="Enter"
					disabled={busy.now}
					onpress={() =>
						answer({
							kind: 'introduced',
							item: step.item.id,
							reason: 'new',
							passage: step.passage?.id ?? null
						})}>Continue</Key
				>
				{@render knew(step)}
				{#if step.added}
					<Key
						quiet
						disabled={busy.now}
						onpress={() => answer({ kind: 'unchosen', item: step.item.id })}>Don't learn this</Key
					>
				{/if}
			{:else if step.kind === 'page'}
				<Key
					shortcut="Enter"
					disabled={busy.now}
					onpress={() => answer({ kind: 'introduced', item: step.item.id, reason: step.reason })}
					>Continue</Key
				>
				{#if step.reason !== 'reteach'}{@render knew(step)}{/if}
			{:else}
				<Key shortcut="Enter" onpress={() => goto('/')}>Continue</Key>
			{/if}
			{#if last !== null || begun}
				<!-- While a word is typed, U is a letter of it. -->
				<Link shortcut={typing !== null && !shown ? undefined : 'u'} disabled={busy.now} onpress={undo}
					>Undo</Link
				>
			{/if}
		{/snippet}
	</Content>
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
