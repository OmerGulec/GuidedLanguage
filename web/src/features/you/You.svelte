<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import {
		answersKept,
		progress,
		saveSettings,
		settings,
		signOut,
		type AnswersKept,
		type Progress,
		type Settings
	} from '../../api/client';
	import Amount from '../../ui/Amount.svelte';
	import Band from '../../ui/Band.svelte';
	import Checkbox from '../../ui/Checkbox.svelte';
	import Choice from '../../ui/Choice.svelte';
	import Content from '../../ui/Content.svelte';
	import { keptPlace } from '../../ui/kept.svelte';
	import Label from '../../ui/Label.svelte';
	import Link from '../../ui/Link.svelte';
	import Passage from '../../ui/Passage.svelte';
	import Section from '../../ui/Section.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import Answers from './Answers.svelte';
	import { EXAMPLE, EXAMPLE_ENGLISH, EXAMPLE_NOTE, EXAMPLE_WORDS, exampleRuby } from './example';
	import HowFar from './HowFar.svelte';
	import { OF_REAL_JAPANESE } from './wording';
	import WordLists from './WordLists.svelte';

	const LAST_HOUR = 23;
	const device = Intl.DateTimeFormat().resolvedOptions().timeZone;

	const SETTINGS = 'settings';

	let found = $state<{ progress: Progress; answers: AnswersKept } | null>(null);
	let chosen = $state<Settings | null>(null);
	// Changes are sent one after another, so the last one made is the one kept.
	let sending = Promise.resolve();

	onMount(async () => {
		chosen = (await answered(settings())) ?? null;
	});

	// The settings don't wait for it.
	onMount(async () => {
		const [far, answers] = await Promise.all([answered(progress()), answered(answersKept())]);
		if (far !== undefined && answers !== undefined) found = { progress: far, answers };
	});

	keptPlace('you', () => chosen !== null && found !== null);

	function change(now: Settings, changed: Partial<Settings>): void {
		const next = { ...now, ...changed };
		chosen = next;
		sending = sending.then(async () => {
			await answered(saveSettings(next));
		});
	}

	async function leave(): Promise<void> {
		await sending;
		await signOut();
		await goto('/sign-in');
	}
</script>

<Band title="You" link={{ name: 'Settings', href: `#${SETTINGS}` }} />
{#if chosen !== null}
	{@const now = chosen}
	<Content>
		<Stack gap="loose" wide>
			{#if found !== null}
				<HowFar progress={found.progress} broughtAlong={found.answers.brought_along > 0} />
				<Answers kept={found.answers} />
			{:else}
				<Section title={OF_REAL_JAPANESE}><Waiting tall>Counting what you know…</Waiting></Section>
			{/if}

			<WordLists />

			<Section title="How Japanese is shown" id={SETTINGS}>
				<Choice
					legend="Colour"
					note="In the Library. Whatever the colour, a red line under a word means you do not know it well yet: dotted while it is new or fading, solid when it is not known."
					options={[
						{
							value: 'role',
							label: 'What each word does',
							note: 'Actions in blue, describing words in orange, grammar in grey, the rest in black.'
						},
						{
							value: 'knowledge',
							label: 'What you know',
							note: 'Red when not known yet, dark red while new or fading, black when known.'
						},
						{ value: 'off', label: 'None', note: 'Black only.' }
					]}
					value={now.colour}
					onchange={(colour) => change(now, { colour })}
				/>
				<Checkbox
					label="Word boundaries"
					note="In the Library, a fine rule under each word and a little space after it."
					checked={now.boundaries}
					onchange={(boundaries) => change(now, { boundaries })}
				/>
				<Choice
					legend="Readings over kanji"
					note="Everywhere, except over what a card asks about. Names always have theirs."
					options={[
						{
							value: 'unknown',
							label: 'Over words not known yet',
							note: 'And over other spellings of words you know, until you know those too.'
						},
						{ value: 'kanji', label: 'Over every word in kanji' },
						{
							value: 'off',
							label: 'None',
							note: "In the Library, a tap still shows a word's reading. Other spellings of words you know count as not known."
						}
					]}
					value={now.readings}
					onchange={(readings) => change(now, { readings })}
				/>

				{#snippet example()}
					<Stack gap="tight">
						<Label>For example</Label>
						<Passage
							size="line"
							text={EXAMPLE}
							taps={EXAMPLE_WORDS}
							ruby={exampleRuby(now.readings)}
							colour={now.colour}
							boundaries={now.boundaries}
						/>
						<Text italic>{EXAMPLE_ENGLISH}</Text>
						<Text size="small">{EXAMPLE_NOTE}</Text>
					</Stack>
				{/snippet}
			</Section>

			<Section title="Each day">
				<Amount
					label="New words and grammar a day"
					min={0}
					value={now.new_budget}
					onchange={(new_budget) => change(now, { new_budget })}
				/>
				<Amount
					label="Grammar among them, at most"
					note="From N3 on, one a day."
					min={0}
					value={now.grammar_cap}
					onchange={(grammar_cap) => change(now, { grammar_cap })}
				/>
				<Amount
					label="Words you added among them, at most"
					note="They come first, in the order you added them."
					min={0}
					value={now.chosen_per_day}
					onchange={(chosen_per_day) => change(now, { chosen_per_day })}
				/>
				<Amount
					label="Reviews a day, at most"
					note="The rest wait for the next day. Words you are still learning are asked on top of them."
					min={0}
					value={now.review_cap}
					onchange={(review_cap) => change(now, { review_cap })}
				/>
				<Amount
					label="Hour a new study day starts"
					note="From 0 to 23. At 4, a day's work runs until 4 the next morning."
					min={0}
					max={LAST_HOUR}
					value={now.day_start_hour}
					onchange={(day_start_hour) => change(now, { day_start_hour })}
				/>
				<Stack gap="tight">
					<Label>Time zone</Label>
					<Text>{now.zone}</Text>
					{#if device !== now.zone}
						<Link onpress={() => change(now, { zone: device })}>
							Use this device's, {device}
						</Link>
					{/if}
				</Stack>
			</Section>

			<Link onpress={leave}>Sign out</Link>
		</Stack>
	</Content>
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
