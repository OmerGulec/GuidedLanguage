<script lang="ts">
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { pastedLists, takeBack, type PastedBefore } from '../../api/client';
	import Link from '../../ui/Link.svelte';
	import Section from '../../ui/Section.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { listed, newAgain, takenBack, WORDS_YOU_KNOW } from './wording';

	let lists = $state<PastedBefore[]>([]);
	let taken = $state<number | null>(null);
	let busy = $state(false);
	// Of a list that was asked whole, nothing can be taken back.
	const open = $derived(lists.filter((list) => list.unasked > 0));

	async function load(): Promise<void> {
		lists = (await answered(pastedLists())) ?? [];
	}

	onMount(load);

	async function take(list: PastedBefore): Promise<void> {
		if (busy) return;
		busy = true;
		await answered(takeBack(list.id));
		taken = list.unasked;
		await load();
		busy = false;
	}
</script>

<Section title="Words you know">
	<Text>{WORDS_YOU_KNOW}</Text>
	{#if taken !== null}<Text>{takenBack(taken)}</Text>{/if}
	{#each open as list (list.id)}
		<Stack gap="tight">
			<Text>{listed(list)}</Text>
			<Link note={newAgain(list)} onpress={() => take(list)}>Take this list back</Link>
		</Stack>
	{/each}
	<Link href="/you/words">Paste a list</Link>
</Section>
