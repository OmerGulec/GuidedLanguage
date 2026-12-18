<script lang="ts">
	import type { Question } from '../../api/client';
	import Choice from '../../ui/Choice.svelte';
	import Label from '../../ui/Label.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';

	interface Props {
		question: Question;
		/** Its place among the text's questions, from 1, and how many there are. */
		number: number;
		count: number;
		/** The option picked, once one is; the first pick is the answer. */
		picked: number | undefined;
		onpick: (option: number) => void;
	}

	let { question, number, count, picked, onpick }: Props = $props();

	const options = $derived(
		question.options.map((label, option) => ({ value: String(option), label }))
	);
	const misread = $derived(
		picked === undefined ? undefined : question.misreadings[String(picked)]
	);

	/** ○ beside the right answer and × beside a wrong one picked. */
	function marked(option: number): string {
		if (option === question.answer) return '○';
		return option === picked ? '×' : ' ';
	}
</script>

<Stack gap="normal">
	<Stack gap="tight">
		<Label>Question {number} of {count}</Label>
		<Text>{question.prompt}</Text>
	</Stack>
	{#if picked === undefined}
		<Choice legend="Your answer" {options} value="" onchange={(value) => onpick(Number(value))} />
	{:else}
		<Stack gap="tight">
			{#each question.options as option, at (at)}
				<Text>{marked(at)} {option}</Text>
			{/each}
		</Stack>
		<Text>{misread === undefined ? 'Right.' : misread.note}</Text>
	{/if}
</Stack>
