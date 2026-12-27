<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import {
		nextStep,
		record,
		SIGNED_OUT,
		type Next,
		type Part,
		type Payload,
		type Step
	} from '../../api/client';
	import { itemHref } from '../../ui/address';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import { scrollDownTo } from '../../ui/scrolling';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import CardFace from './CardFace.svelte';
	import ItemPage from './ItemPage.svelte';
	import { marks } from './marks';
	import NewWord from './NewWord.svelte';
	import Outcome from './Outcome.svelte';
	import { allRight, type Asked, shuffled } from './picking';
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
	let busy = $state(false);
	let clockAhead = $state(false);
	// The last answer's event, which Undo retracts.
	let last = $state<string | null>(null);

	async function load(): Promise<void> {
		const found = await nextStep(part);
		if (found === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		next = found;
		shown = false;
		asked = found.step.kind === 'card' ? shuffled(found.step.picks) : [];
		choosing = false;
		picked = [];
	}

	onMount(load);

	async function answer(payload: Payload): Promise<void> {
		busy = true;
		const outcome = await record(payload);
		if (outcome === SIGNED_OUT) {
			await goto('/sign-in');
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

	function mark(card: Card, passed: boolean): Promise<void> {
		return answer({
			kind: 'reviewed',
			card: card.card,
			passed,
			method: asked.length > 0 ? 'choice' : 'self',
			// What was picked, a line for each question, so the words mixed up can be asked again.
			answer: picked.length > 0 ? picked.join('\n') : null,
			passage: card.passage?.id ?? null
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
	}

	async function undo(): Promise<void> {
		if (last === null) return;
		busy = true;
		const outcome = await record({ kind: 'retracted', event: last });
		if (outcome === SIGNED_OUT) {
			await goto('/sign-in');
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

<Band
	title={TITLES[part]}
	note={next === null || next.left === 0 ? undefined : `${next.left} left`}
	progress={next === null
		? undefined
		: { done: answered, total: answered + next.left, label: 'Done this session' }}
/>

{#if next !== null}
	{@const step = next.step}
	{@const picking = step.kind === 'card' && asked.length > 0 ? step : null}
	{@const right = allRight(asked, picked)}
	{#snippet outcome()}
		{#if picking !== null}<Outcome card={picking} {asked} {picked} {right} />{/if}
	{/snippet}
	<Content heading={picking !== null && shown ? outcome : undefined}>
		<Stack gap="loose">
			{#if clockAhead}
				<Notice>This device's clock is ahead of the server's, so the answer was not kept.</Notice>
			{/if}

			{#if step.kind === 'card' && picking === null}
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
				/>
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
				{#if picking !== null && shown}
					<Key shortcut="Enter" disabled={busy} onpress={() => mark(step, right)}>Continue</Key>
					{#if right}
						<Key quiet shortcut="g" disabled={busy} onpress={() => mark(step, false)}>I guessed</Key>
					{/if}
				{:else if picking !== null}
					{#if !choosing}
						<Key shortcut="Enter" onpress={() => (choosing = true)}>Show choices</Key>
					{/if}
					<Key quiet shortcut="d" onpress={reveal}>I don't know</Key>
				{:else if shown}
					<Key shortcut="p" disabled={busy} onpress={() => mark(step, true)}>Pass</Key>
					<Key quiet shortcut="f" disabled={busy} onpress={() => mark(step, false)}>Fail</Key>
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
			{:else if step.kind === 'page'}
				<Key
					shortcut="Enter"
					disabled={busy}
					onpress={() => answer({ kind: 'introduced', item: step.item.id, reason: step.reason })}
					>Continue</Key
				>
				{#if step.reason === 'lesson'}
					<Key
						quiet
						shortcut="k"
						disabled={busy}
						onpress={() =>
							answer({
								kind: 'marked',
								item: step.item.id,
								status: 'known',
								reason: 'lesson'
							})}>I know this</Key
					>
				{/if}
			{:else}
				<Key shortcut="Enter" onpress={() => goto('/')}>Continue</Key>
			{/if}
			{#if last !== null}
				<Link shortcut="u" onpress={undo}>Undo</Link>
			{/if}
		{/snippet}
	</Content>
{/if}
