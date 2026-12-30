<script lang="ts">
	import { answered } from '../../api/answered';
	import { copyOfAnswers, type AnswersKept } from '../../api/client';
	import Link from '../../ui/Link.svelte';
	import Section from '../../ui/Section.svelte';
	import Text from '../../ui/Text.svelte';
	import { answers, copied, copyName } from './wording';

	let { kept }: { kept: AnswersKept } = $props();

	let saved = $state<Date | null>(null);
	const last = $derived(saved ?? (kept.last_copy === null ? null : new Date(kept.last_copy)));

	/** Fetched whole before it is handed over, so a copy that never came is not called saved. */
	async function save(): Promise<void> {
		const copy = await answered(copyOfAnswers());
		if (copy === undefined) return;
		saved = new Date();
		const file = document.createElement('a');
		file.href = URL.createObjectURL(copy);
		file.download = copyName(saved);
		file.click();
	}
</script>

<Section title="Your answers">
	<Text>{answers(kept.total, kept.brought_along)}</Text>
	<Link note={copied(last)} onpress={save}>Save a copy</Link>
</Section>
