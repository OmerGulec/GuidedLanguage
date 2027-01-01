<script lang="ts">
	import type { Snippet } from 'svelte';

	import type { Passage as PassageView, Word } from '../../api/client';
	import { distinct } from '../../langs/ja/kana';
	import Accent from '../../ui/Accent.svelte';
	import Beside from '../../ui/Beside.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Label from '../../ui/Label.svelte';
	import Passage from '../../ui/Passage.svelte';
	import type { Span } from '../../ui/spans';
	import Stack from '../../ui/Stack.svelte';
	import Terms from '../../ui/Terms.svelte';
	import Text from '../../ui/Text.svelte';
	import { readings } from './marks';
	import Meanings from './Meanings.svelte';

	interface Props {
		word: Word;
		spelling: string;
		passage: PassageView | null;
		/** Where the word stands in the passage. */
		marks: Span[];
		/** Whether what it means is asked of the learner below, and so not said here. */
		asked?: boolean;
		/** More about how the word is met, after its sentence. */
		children?: Snippet;
	}

	let { word, spelling, passage, marks, asked = false, children }: Props = $props();

	const page = $derived(word.page ?? null);
	const read = $derived(readings(word, spelling));
	// How this spelling is read, where the word's first reading is another.
	const own = $derived(word.written.find((other) => other.spelling === spelling)?.reading ?? null);
	const [first, ...others] = $derived(
		read === '' ? [] : distinct(own === null ? word.readings : [own, ...word.readings])
	);
	const usual = $derived(word.usual === spelling ? null : word.usual);
	const also = $derived(
		word.written.map((other) => other.spelling).filter((s) => s !== spelling && s !== usual)
	);
	// What the word means in this spelling, where that is less than in others.
	const narrower = $derived(
		word.written.find((other) => other.spelling === spelling)?.means ?? null
	);
	const apart = $derived(word.written.find((other) => other.apart !== null)?.apart ?? null);
</script>

{#snippet entry()}
	<Stack gap="loose">
		<Stack gap="tight">
			<Japanese size="word" letters={spelling.length}>{spelling}</Japanese>
			{#if first !== undefined}
				<Text>
					<!-- The accent is of the word's first reading. -->
					<Accent reading={first} accent={own === null ? (page?.accent ?? null) : null} />
				</Text>
				{#if others.length > 0}
					<Text size="small">Also read <Japanese>{others.join('、')}</Japanese></Text>
				{/if}
			{:else if page !== null && page.accent !== null}
				<Text><Accent reading={spelling} accent={page.accent} /></Text>
			{/if}
			{#if page === null}
				{#if !asked}<Meanings {word} />{/if}
			{:else}
				<Text size="title">{narrower ?? word.meaning.join('; ')}</Text>
				{#if narrower !== null}
					<Text size="small">In its other spellings: {word.meaning.join('; ')}</Text>
				{/if}
			{/if}
			{#if usual !== null}
				<Text size="small">Mostly written <Japanese>{usual}</Japanese></Text>
			{/if}
			{#if also.length > 0}
				<Text size="small">Also written <Japanese>{also.join('、')}</Japanese></Text>
			{/if}
			{#if apart !== null}<Text><Bilingual text={apart} /></Text>{/if}
		</Stack>
		{#if page !== null && page.hook !== null}
			<Stack gap="tight">
				<Label>To remember it</Label>
				<Text size="lead"><Bilingual text={page.hook} /></Text>
			</Stack>
		{/if}
		{#if passage !== null}
			<Stack gap="tight">
				<Passage size="line" text={passage.text} ruby={passage.ruby} {marks} />
				{#if passage.translation !== null}<Text italic>{passage.translation}</Text>{/if}
			</Stack>
		{/if}
		{@render children?.()}
	</Stack>
{/snippet}

{#if page !== null && (page.kanji.length > 0 || page.mixed.length > 0)}
	<Beside>
		{@render entry()}
		{#snippet beside()}
			<Stack gap="loose">
				{#if page.kanji.length > 0}
					<Stack gap="tight">
						<Label>Its kanji</Label>
						<Terms terms={page.kanji} written={(kanji) => kanji.kanji}>
							{#snippet row(kanji)}
								<Text bold>{kanji.means}</Text>
								{#if kanji.seen_in !== null}
									<Text size="small">
										as in <Japanese>{kanji.seen_in.word}</Japanese> (<Japanese
											>{kanji.seen_in.reading}</Japanese
										>), {kanji.seen_in.means}
									</Text>
								{/if}
							{/snippet}
						</Terms>
					</Stack>
				{/if}
				{#if page.mixed.length > 0}
					<Stack gap="normal">
						<Label>Easily mixed up with</Label>
						{#each page.mixed as other (other.word)}
							<Stack gap="tight">
								<Text>
									<Japanese size="lead">{other.word}</Japanese>
									{#if other.reading !== other.word}<Japanese>{other.reading}</Japanese>{/if}
									{other.means}
								</Text>
								<Text size="small"><Bilingual text={other.apart} /></Text>
							</Stack>
						{/each}
					</Stack>
				{/if}
			</Stack>
		{/snippet}
	</Beside>
{:else}
	{@render entry()}
{/if}
