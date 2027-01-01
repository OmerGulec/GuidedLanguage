<script lang="ts">
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { dayList, readingStart, today, type DayList, type Today } from '../../api/client';
	import Content from '../../ui/Content.svelte';
	import Facing from '../../ui/Facing.svelte';
	import { keptPlace } from '../../ui/kept.svelte';
	import { phone } from '../../ui/narrow';
	import Waiting from '../../ui/Waiting.svelte';
	import DayCards from './DayCards.svelte';
	import DayWork from './DayWork.svelte';
	import { listHref, type Open } from './wording';

	/** The list the learner opened; null for the day, and what stands beside it by itself. */
	let { open }: { open: Open | null } = $props();

	let day = $state<Today | null>(null);
	let starts = $state<string | null>(null);
	let found = $state<{ open: Open; list: DayList } | null>(null);

	onMount(async () => {
		day = (await answered(today())) ?? null;
		if (day === null || day.reading === 0 || day.lessons + day.reviews + day.new > 0) return;
		// Finding the next text takes longer than the day, which does not wait for it.
		starts = (await answered(readingStart()))?.line ?? null;
	});

	const address = (list: Open): string => listHref(list.show, list.of);

	$effect(() => {
		const asked = open;
		if (asked === null) return;
		void answered(dayList(asked.show, asked.of)).then((list) => {
			if (list !== undefined && open !== null && address(open) === address(asked)) {
				found = { open: asked, list };
			}
		});
	});

	const shown = $derived.by(() => {
		if (open !== null) return found === null ? null : { of: found.open.of, list: found.list };
		return day?.beside == null ? null : { of: null, list: day.beside };
	});
	const current = $derived.by(() => {
		if (phone.current) return undefined;
		if (open !== null) return address(open);
		return day?.beside == null ? undefined : listHref(day.beside.show);
	});

	keptPlace('today', () =>
		open === null ? day !== null : found !== null && address(found.open) === address(open)
	);
</script>

<Facing first={open === null ? 'left' : 'right'}>
	{#snippet left()}
		{#if day !== null}
			<DayWork {day} {starts} open={current} />
		{:else}
			<Content><Waiting>One moment…</Waiting></Content>
		{/if}
	{/snippet}
	{#snippet right()}
		{#if shown !== null}
			<DayCards list={shown.list} of={shown.of} {day} />
		{:else if open !== null}
			<Content><Waiting>One moment…</Waiting></Content>
		{/if}
	{/snippet}
</Facing>
