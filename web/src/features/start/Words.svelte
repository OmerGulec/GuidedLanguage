<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import { SvelteMap } from 'svelte/reactivity';

	import { answered } from '../../api/answered';
	import { markList, readList, settings, type ListRead } from '../../api/client';
	import { back } from '../../ui/back';
	import Band from '../../ui/Band.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Lines from '../../ui/Lines.svelte';
	import Notice from '../../ui/Notice.svelte';
	import { scrollDownTo } from '../../ui/scrolling';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Found from './Found.svelte';
	import { ASKED, EMPTY, NO_JAPANESE, NO_LIST, TAKES } from './wording';

	/** Whether it is asked on the way in, or later, under You. */
	let { first }: { first: boolean } = $props();

	const when = $derived(first ? 'first' : 'later');

	let text = $state('');
	let wrong = $state<string | null>(null);
	let busy = $state(false);
	let clockAhead = $state(false);
	let reviewsADay = $state<number | null>(null);
	// What was found is a step of its own, so that Back leads to the list, still in its box.
	let read = $state.raw<ListRead | null>(null);
	// The boxes the learner turned, kept for when the list is changed and read again.
	const turned = new SvelteMap<string, boolean>();
	const found = $derived(page.state.listRead === true ? read : null);

	onMount(async () => {
		reviewsADay = (await answered(settings()))?.review_cap ?? null;
	});

	$effect(() => {
		// Either step opens at its top.
		void found;
		scrollDownTo(0);
	});

	async function find(): Promise<void> {
		wrong = text.trim() === '' ? EMPTY[when] : null;
		if (wrong === null) {
			const outcome = await whileBusy(() => answered(readList(text)));
			if (outcome === undefined) return;
			if (outcome.kind === 'read') {
				read = outcome;
				clockAhead = false;
				await goto('', { shallow: true, state: { listRead: true } });
				return;
			}
			wrong = NO_JAPANESE;
		}
		scrollDownTo(0);
	}

	/** The keys work again also where the server did not answer, so that it can be asked again. */
	async function whileBusy<T>(asking: () => Promise<T>): Promise<T> {
		busy = true;
		try {
			return await asking();
		} finally {
			busy = false;
		}
	}

	async function start(list: string, words: string[]): Promise<void> {
		const marked =
			words.length === 0 ? [] : await whileBusy(() => answered(markList(list, words)));
		if (marked === undefined) return;
		clockAhead = marked.length < words.length;
		if (clockAhead) scrollDownTo(0);
		else await goto(first ? '/' : '/you', { replace: true });
	}
</script>

{#if found !== null && reviewsADay !== null}
	<Found
		list={found}
		{turned}
		{reviewsADay}
		{clockAhead}
		{busy}
		done={first ? 'Start learning' : 'Mark them known'}
		onstart={(words) => start(found.id, words)}
		onchange={() => history.back()}
	/>
{:else}
	<Band title="Words you know" note={first ? '2 of 2' : undefined} />
	<Content>
		<Stack>
			{#if wrong !== null}<Notice><Bilingual text={wrong} /></Notice>{/if}
			<Text>{ASKED[when]}</Text>
			<Lines label="Your words" note={TAKES} bind:value={text} />
			{#if first}<Text>{NO_LIST}</Text>{/if}
		</Stack>
		{#snippet actions()}
			<Key disabled={busy} onpress={find}>Find them</Key>
			{#if first}
				<Key quiet onpress={() => goto('/', { replace: true })}>Skip</Key>
			{:else}
				<Key quiet onpress={() => back('/you')}>Back</Key>
			{/if}
		{/snippet}
	</Content>
{/if}
