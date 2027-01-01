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
	import { Busy } from '../../ui/busy.svelte';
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
	const busy = new Busy();
	let clockAhead = $state(false);
	let reviewsADay = $state<number | null>(null);
	// What was found is a step of its own, so that Back leads to the list, still in its box.
	let read = $state.raw<ListRead | null>(null);
	// The boxes the learner turned, kept for when the list is changed and read again.
	const turned = new SvelteMap<string, boolean>();
	let leaving = $state(false);
	const found = $derived(leaving || page.state.listRead === true ? read : null);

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
			const outcome = await busy.during(() => answered(readList(text)));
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

	async function start(list: string, words: string[]): Promise<void> {
		await busy.during(async () => {
			const marked = words.length === 0 ? [] : await answered(markList(list, words));
			if (marked === undefined) return;
			clockAhead = marked.length < words.length;
			if (clockAhead) scrollDownTo(0);
			else await leave();
		});
	}

	/** What was found has an entry of its own in the browser's history, above the list's. The next screen
	 * is opened from the list's, or Back from it would lead to an address and no screen. */
	async function leave(): Promise<void> {
		leaving = true;
		await new Promise((moved) => {
			addEventListener('popstate', moved, { once: true });
			history.back();
		});
		if (first) await goto('/');
		else back('/you');
	}
</script>

{#if found !== null && reviewsADay !== null}
	<Found
		list={found}
		{turned}
		{reviewsADay}
		{clockAhead}
		busy={busy.now}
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
			<Lines first label="Your words" note={TAKES} bind:value={text} />
			{#if first}<Text>{NO_LIST}</Text>{/if}
		</Stack>
		{#snippet actions()}
			<Key disabled={busy.now} onpress={find}>Find them</Key>
			{#if first}
				<Key quiet onpress={() => goto('/', { replace: true })}>Skip</Key>
			{:else}
				<Key quiet onpress={() => back('/you')}>Back</Key>
			{/if}
		{/snippet}
	</Content>
{/if}
