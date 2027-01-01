<script lang="ts">
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { pastedLists, takeBack, type PastedBefore } from '../../api/client';
	import { Busy } from '../../ui/busy.svelte';
	import Link from '../../ui/Link.svelte';
	import Section from '../../ui/Section.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { listed, newAgain, takenBack, WORDS_YOU_KNOW } from './wording';

	let lists = $state<PastedBefore[]>([]);
	let taken = $state<number | null>(null);
	const busy = new Busy();
	// Of a list that was asked whole, nothing can be taken back.
	const open = $derived(lists.filter((list) => list.unasked > 0));

	async function load(): Promise<void> {
		lists = (await answered(pastedLists())) ?? [];
	}

	onMount(load);

	async function take(list: PastedBefore): Promise<void> {
		await busy.during(async () => {
			await answered(takeBack(list.id));
			taken = list.unasked;
			await load();
		});
	}
</script>

<Section title="Words you know">
	<Text>{WORDS_YOU_KNOW}</Text>
	{#if taken !== null}<Text>{takenBack(taken)}</Text>{/if}
	{#each open as list (list.id)}
		<Stack gap="tight">
			<Text>{listed(list)}</Text>
			<Link note={newAgain(list)} disabled={busy.now} onpress={() => take(list)}>Take this list back</Link>
		</Stack>
	{/each}
	<Link href="/you/words">Paste a list</Link>
</Section>
