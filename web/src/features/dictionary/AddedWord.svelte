<script lang="ts">
	import type { Added } from '../../api/client';
	import Beside from '../../ui/Beside.svelte';
	import Choice from '../../ui/Choice.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import OwnSentence from '../../ui/OwnSentence.svelte';
	import Remark from '../../ui/Remark.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { comes, NOT_SURE } from './wording';

	interface Props {
		added: Added;
		/** What the dictionary says the word means, where the learner may say which it was. */
		meanings: string[];
		ontell: (told: Partial<Pick<Added, 'meaning' | 'source'>>) => void;
		/** Takes the choice back. */
		onleave: () => void;
	}

	let { added, meanings, ontell, onleave }: Props = $props();

	// As much as the server keeps.
	const LONGEST_SOURCE = 100;
	const UNPICKED = '';

	const options = $derived([
		...meanings.map((meaning) => ({ value: meaning, label: meaning })),
		{ value: UNPICKED, label: NOT_SURE }
	]);
</script>

<!-- A word the learner chose: that is all it takes, and the rest is there to change. -->
{#snippet told()}
	<Stack>
		{#if added.comes !== null}
			<Stack gap="tight">
				<Text>{comes(added.comes)}</Text>
				<Link onpress={onleave}>Don't learn this</Link>
			</Stack>
		{/if}
		{#if added.met !== null && added.met.sentence !== null}
			<Stack gap="tight">
				<Label>Your sentence</Label>
				<OwnSentence {...added.met} source={null} />
			</Stack>
		{/if}
		<Remark
			label="Where it is from, if you like"
			longest={LONGEST_SOURCE}
			value={added.source ?? ''}
			onchange={(source) => ontell({ source: source === '' ? null : source })}
		/>
	</Stack>
{/snippet}

{#if meanings.length > 0}
	<Beside>
		{@render told()}
		{#snippet beside()}
			<Choice
				legend="What it means there"
				{options}
				value={added.meaning ?? UNPICKED}
				onchange={(picked) => ontell({ meaning: picked === UNPICKED ? null : picked })}
			/>
		{/snippet}
	</Beside>
{:else}
	{@render told()}
{/if}
