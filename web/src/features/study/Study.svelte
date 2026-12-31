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
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import OwnSentence from '../../ui/OwnSentence.svelte';
	import { scrollDownTo } from '../../ui/scrolling';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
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
	import { DONE, TITLES } from './wording';

	type Card = Extract<Step, { kind: 'card' }>;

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
	let busy = $state(false);
	let clockAhead = $state(false);
	// The last answer's event, which Undo retracts.
	let last = $state<string | null>(null);

	async function load(): Promise<void> {
		const found = await nextStep(part);
		if (found === SIGNED_OUT) {
			await enter();
			return;
		}
		next = found;
		shown = false;
		const card = found.step.kind === 'card' ? found.step : null;
		asked = card === null ? [] : shuffled(card.picks);
		typing = card === null ? null : typed(card);
		choosing = false;
		picked = [];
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

	async function answer(payload: Payload): Promise<void> {
		busy = true;
		const outcome = await record(payload);
		if (outcome === SIGNED_OUT) {
			await enter();
			return;
		}
		clockAhead = outcome === 'clock ahead';
		if (!clockAhead) {
			last = outcome;
			answered += 1;
		}
		await load();
		busy = false;
	}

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

	function mark(card: Card, passed: boolean): Promise<void> {
		// What was picked, a line for each question, so the words mixed up can be asked again; or
		// what was typed, a line for each try.
		const given = typing?.tries ?? picked;
		return answer({
			kind: 'reviewed',
			card: card.card,
			passed,
			method: typing !== null ? 'typed' : asked.length > 0 ? 'choice' : 'self',
			answer: given.length > 0 ? given.join('\n') : null,
			passage: card.passage?.id ?? null
		});
	}

	async function check(): Promise<void> {
		const checked = typing;
		if (checked === null || busy) return;
		busy = true;
		if ((await checked.check()) === SIGNED_OUT) {
			await enter();
			return;
		}
		if (checked.over) reveal();
		busy = false;
	}

	function pick(choice: string): void {
		picked = [...picked, choice];
		if (picked.length === asked.length) reveal();
	}

	/** The answer opens at its top, wherever the choices were scrolled to. */
	function reveal(): void {
		shown = true;
		scrollDownTo(0);
	}

	async function undo(): Promise<void> {
		if (last === null) return;
		busy = true;
		const outcome = await record({ kind: 'retracted', event: last });
		if (outcome === SIGNED_OUT) {
			await enter();
			return;
		}
		last = null;
		answered -= 1;
		await load();
		busy = false;
	}

	function unhandled(step: never): never {
		throw new Error(`no screen for the step ${JSON.stringify(step)}`);
	}
</script>

{#snippet knew(page: Exclude<Step, { kind: 'card' | 'done' }>)}
	<Key quiet shortcut="k" disabled={busy} onpress={() => answer(known(page))}>I knew this</Key>
{/snippet}

<Band
	title={TITLES[part]}
	note={next === null || next.left === 0 ? undefined : `${next.left} left`}
	progress={next === null
		? undefined
		: { done: answered, total: answered + next.left, label: 'Done this session' }}
/>

{#if next !== null}
	{@const step = next.step}
	{@const marked = step.kind === 'card' && (typing !== null || asked.length > 0) ? step : null}
	{@const right = typing?.right ?? allRight(asked, picked)}
	{#snippet outcome()}
		{#if typing instanceof Reading}
			<ReadingOutcome reading={typing} />
		{:else if marked !== null && typing !== null}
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
					<Key shortcut="p" disabled={busy} onpress={() => mark(step, true)}>Pass</Key>
					<Key quiet shortcut="f" disabled={busy} onpress={() => mark(step, false)}>Fail</Key>
				{:else if marked !== null && shown}
					<Key shortcut="Enter" disabled={busy} onpress={() => mark(step, right)}>Continue</Key>
					{#if right && typing === null}
						<Key quiet shortcut="g" disabled={busy} onpress={() => mark(step, false)}>I guessed</Key>
					{/if}
				{:else if typing !== null}
					<Key shortcut="Enter" disabled={busy || typing.text === ''} onpress={check}>Check</Key>
					<Key quiet disabled={busy} onpress={reveal}>I don't know</Key>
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
					disabled={busy}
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
						disabled={busy}
						onpress={() => answer({ kind: 'unchosen', item: step.item.id })}>Don't learn this</Key
					>
				{/if}
			{:else if step.kind === 'page'}
				<Key
					shortcut="Enter"
					disabled={busy}
					onpress={() => answer({ kind: 'introduced', item: step.item.id, reason: step.reason })}
					>Continue</Key
				>
				{#if step.reason !== 'reteach'}{@render knew(step)}{/if}
			{:else}
				<Key shortcut="Enter" onpress={() => goto('/')}>Continue</Key>
			{/if}
			{#if last !== null}
				<Link shortcut="u" onpress={undo}>Undo</Link>
			{/if}
		{/snippet}
	</Content>
{/if}
