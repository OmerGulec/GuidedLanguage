<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import {
		nextPassage,
		record,
		SIGNED_OUT,
		type Payload,
		type Reading,
		type Span
	} from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { shownItem } from './entry';
	import Lookup from './Lookup.svelte';

	let reading = $state<Reading | null>(null);
	let picked = $state<Span | null>(null);
	let translated = $state(false);
	let busy = $state(false);
	let clockAhead = $state(false);
	// Whether the passage just read was the last of the day's reading.
	let finished = $state(false);
	// Spans already looked up or missed in this passage, so each is recorded once.
	let looked = $state(new Set<string>());
	let missed = $state(new Set<string>());

	async function load(): Promise<void> {
		const found = await nextPassage();
		if (found === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		finished = reading !== null && reading.left > 0 && found.left === 0;
		reading = found;
		picked = null;
		translated = false;
		looked = new Set();
		missed = new Set();
	}

	onMount(load);

	async function tell(payload: Payload): Promise<void> {
		const outcome = await record(payload);
		if (outcome === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		clockAhead = outcome === 'clock ahead';
	}

	const where = (span: Span): string => `${span.start}:${span.end}`;

	/** A tap is a lookup, whether or not the reading was shown (v1, Library). */
	function pick(span: Span): void {
		picked = span;
		const passage = reading?.passage;
		if (passage === null || passage === undefined || looked.has(where(span))) return;

		looked = new Set([...looked, where(span)]);
		const item = shownItem(passage, span);
		if (item === null) return;
		const surface = passage.text.slice(span.start, span.end);
		void tell({ kind: 'looked-up', item, passage: passage.id, surface, context: passage.text });
	}

	function miss(span: Span): void {
		const passage = reading?.passage;
		if (passage === null || passage === undefined || missed.has(where(span))) return;

		const item = shownItem(passage, span);
		if (item === null) return;
		missed = new Set([...missed, where(span)]);
		const surface = passage.text.slice(span.start, span.end);
		void tell({ kind: 'missed', item, passage: passage.id, surface, context: passage.text });
	}

	async function done(passage: string): Promise<void> {
		busy = true;
		await tell({ kind: 'read', passage, modality: 'reading' });
		await load();
		busy = false;
	}
</script>

<Band
	title="Library"
	note={reading === null || reading.left === 0 ? undefined : `${reading.left} left today`}
/>

{#if reading !== null}
	{@const passage = reading.passage}
	<Content>
		<Stack gap="loose">
			{#if clockAhead}
				<Notice>This device's clock is ahead of the server's, so what you did was not kept.</Notice>
			{/if}
			{#if finished}
				<Text>That was the day's reading. Read on as long as you like.</Text>
			{/if}

			{#if passage === null}
				<Text size="lead">You have read every passage in the library.</Text>
			{:else}
				<Passage
					text={passage.text}
					ruby={passage.ruby}
					taps={passage.spans}
					{picked}
					onpick={(tap) => pick(tap)}
				/>
				<Stack gap="tight">
					{#if translated}
						<Text italic size="lead">{passage.translation}</Text>
					{:else}
						<Link shortcut="t" onpress={() => (translated = true)}>Show translation</Link>
					{/if}
					<Link href={passage.source.link} external>From {passage.source.name}</Link>
				</Stack>
			{/if}
		</Stack>

		{#snippet aside()}
			{#if passage !== null && picked !== null}
				{@const span = picked}
				<Lookup
					{passage}
					{span}
					missed={missed.has(where(span))}
					onmiss={() => miss(span)}
					onclose={() => (picked = null)}
				/>
			{/if}
		{/snippet}

		{#snippet actions()}
			{#if passage !== null}
				<Key shortcut="Enter" disabled={busy} onpress={() => done(passage.id)}>Done</Key>
			{:else}
				<Key shortcut="Enter" onpress={() => goto('/')}>Today</Key>
			{/if}
		{/snippet}
	</Content>
{/if}
