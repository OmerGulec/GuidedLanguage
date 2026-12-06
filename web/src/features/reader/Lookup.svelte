<script lang="ts">
	import type { Passage, Span, Word } from '../../api/client';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Printed from '../../ui/Printed.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { shownItem } from './entry';

	interface Props {
		passage: Passage;
		span: Span;
		/** Whether the learner has said they did not get it. */
		missed: boolean;
		onmiss: () => void;
		onclose: () => void;
	}

	let { passage, span, missed, onmiss, onclose }: Props = $props();

	const STATUS: Record<Span['status'], string> = {
		known: 'You know this.',
		fading: 'You are starting to forget this.',
		unknown: 'Not known yet.'
	};

	const views = $derived(span.items.flatMap((item) => passage.items[item] ?? []));
	const written = $derived(passage.text.slice(span.start, span.end));

	/** The word as the dictionary lists it, in the spelling the passage uses where it can. */
	function listed(word: Word): string {
		if ([...word.spellings, ...word.readings].includes(written)) return written;
		return word.spellings[0] ?? word.readings[0] ?? written;
	}

	function readings(word: Word): string {
		const shown = listed(word);
		return word.readings.length === 1 && word.readings[0] === shown ? '' : word.readings.join('、');
	}
</script>

<Stack gap="normal">
	{#if views.length === 0}
		<Stack gap="tight">
			<Japanese size="title">{written}</Japanese>
			<Text>Grammar you have not met yet.</Text>
		</Stack>
	{:else}
		{#if views.length > 1}
			<Text>This form has more than one use. The ones you have met:</Text>
		{/if}
		{#each views as view (view.id)}
			{#if view.kind === 'word'}
				<Stack gap="tight">
					<Label>Word</Label>
					<Text>
						<Japanese size="title">{listed(view)}</Japanese>
						{#if readings(view) !== ''}<Japanese size="lead">{readings(view)}</Japanese>{/if}
					</Text>
					<Text>{view.meaning.join('; ')}</Text>
				</Stack>
			{:else}
				<Stack gap="tight">
					<Label>Grammar</Label>
					{#if view.written !== null}
						<Japanese size="title"><Printed {...view.written} /></Japanese>
					{/if}
					<Text bold><Printed {...view.name} /></Text>
					{#if view.key !== null}<Text><Printed {...view.key} /></Text>{/if}
				</Stack>
			{/if}
		{/each}
		<Text>{STATUS[span.status]}</Text>
		{#if missed}
			<Text>Noted.</Text>
		{:else if shownItem(passage, span) !== null}
			<Link onpress={onmiss}>I didn't get this</Link>
		{/if}
	{/if}
	<Link shortcut="Escape" onpress={onclose}>Close</Link>
</Stack>
