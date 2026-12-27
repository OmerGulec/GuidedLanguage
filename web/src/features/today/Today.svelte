<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	import { SIGNED_OUT, today, type Today } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Steps from '../../ui/Steps.svelte';
	import Text from '../../ui/Text.svelte';

	let day = $state<Today | null>(null);

	onMount(async () => {
		const found = await today();
		if (found === SIGNED_OUT) {
			await goto('/sign-in');
			return;
		}
		day = found;
	});

	function dated(day: string): string {
		return new Date(`${day}T12:00`).toLocaleDateString('en-GB', {
			weekday: 'long',
			day: 'numeric',
			month: 'long'
		});
	}

	function counted(amount: number, noun: string): string {
		return amount === 1 ? noun : `${noun}s`;
	}

	function step(name: string, href: string, amount: number, noun: string, done: boolean) {
		return { name, href, amount, unit: counted(amount, noun), empty: done ? 'Done' : 'None today' };
	}

	function stepsOf(day: Today) {
		// Only a learner who came with grammar has lessons ahead of the reviews.
		const lessons = step('Lessons', '/lessons', day.lessons, 'lesson', true);
		return [
			...(day.lessons + day.taught > 0 ? [lessons] : []),
			step('Reviews', '/reviews', day.reviews, 'card', day.reviewed > 0),
			step('New', '/new', day.new, 'item', day.met > 0),
			step('Reading', '/library', day.reading, 'word', true)
		];
	}

	function soFar(day: Today): string {
		const done = [
			`${day.reviewed} ${counted(day.reviewed, 'card')} reviewed`,
			`${day.met} new ${counted(day.met, 'item')} met`
		];
		if (day.taught > 0) done.unshift(`${day.taught} ${counted(day.taught, 'lesson')} read`);
		return `So far today: ${done.join(', ')}.`;
	}

	const steps = $derived(day === null ? [] : stepsOf(day));
	// The first step with something left; none once the day is done.
	const current = $derived(steps.find((step) => step.amount > 0) ?? null);
</script>

<Band title="Today" note={day === null ? undefined : dated(day.day)} />
{#if day !== null}
	<Content>
		<Stack gap="loose">
			<Steps
				label="The day's work"
				{steps}
				current={current === null ? null : steps.indexOf(current)}
			/>
			{#if day.taught + day.reviewed + day.met > 0}
				<Text>{soFar(day)}</Text>
			{/if}
			{#if current === null}
				<Text>Done for today. The Library has more to read whenever you like.</Text>
			{/if}
		</Stack>
		{#snippet actions()}
			{#if current === null}
				<Link href="/library">Read more</Link>
			{:else}
				<Key shortcut="Enter" onpress={() => goto(current.href)}>Continue</Key>
			{/if}
		{/snippet}
	</Content>
{/if}
