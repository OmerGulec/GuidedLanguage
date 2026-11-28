<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import { nextStep, record, SIGNED_OUT, type Next, type Part, type Payload } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import CardFace from './CardFace.svelte';
	import ItemPage from './ItemPage.svelte';
	import NewWord from './NewWord.svelte';
	import { DONE, TITLES } from './wording';

	let { part }: { part: Part } = $props();

	let next = $state<Next | null>(null);
	let answered = $state(0);
	let shown = $state(false);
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
	<Content>
		<Stack gap="loose">
			{#if clockAhead}
				<Notice>This device's clock is ahead of the server's, so the answer was not kept.</Notice>
			{/if}

			{#if step.kind === 'card'}
				<CardFace card={step} {shown} />
			{:else if step.kind === 'meeting'}
				<NewWord meeting={step} />
			{:else if step.kind === 'page'}
				<ItemPage page={step} />
			{:else if step.kind === 'done'}
				<Text size="lead">{DONE[part]}</Text>
			{:else}
				{unhandled(step)}
			{/if}
		</Stack>

		{#snippet actions()}
			{#if step.kind === 'card'}
				{#if shown}
					<Key
						shortcut="p"
						disabled={busy}
						onpress={() =>
							answer({
								kind: 'reviewed',
								card: step.card,
								passed: true,
								method: 'self',
								passage: step.passage?.id ?? null
							})}>Pass</Key
					>
					<Key
						quiet
						shortcut="f"
						disabled={busy}
						onpress={() =>
							answer({
								kind: 'reviewed',
								card: step.card,
								passed: false,
								method: 'self',
								passage: step.passage?.id ?? null
							})}>Fail</Key
					>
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
			{:else}
				<Key shortcut="Enter" onpress={() => goto('/')}>Continue</Key>
			{/if}
			{#if last !== null}
				<Link shortcut="u" onpress={undo}>Undo</Link>
			{/if}
		{/snippet}
	</Content>
{/if}
