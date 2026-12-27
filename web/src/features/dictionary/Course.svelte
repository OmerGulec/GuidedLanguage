<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import type { CourseSection, GrammarRow } from './answers';
	import { entry, TITLES, type Show } from './wording';

	interface Props {
		show: Show;
		/** The sections with their rows that the list shows. */
		sections: CourseSection[];
		/** The lessons that come up next. */
		next: string[];
		/** The sections that start open. */
		opened: (section: CourseSection) => boolean;
		onback: () => void;
	}

	let { show, sections, next, opened, onback }: Props = $props();

	const every = $derived(sections.flatMap((section) => section.rows));

	/** Whether a lesson waits for grammar already learned, as an import or a mark leaves it. */
	const relearned = $derived(
		every.some((row) => next.includes(row.id) && row.status !== null && row.status !== 'to come')
	);

	/** How many were learned of those that are ever asked; in any other list, how many there are. */
	function counted(rows: GrammarRow[]): string {
		const asked = rows.filter((row) => row.status !== null);
		if (show !== 'all') return String(asked.length);
		return `${asked.filter((row) => row.status !== 'to come').length} of ${asked.length}`;
	}

	function note(row: GrammarRow): string | undefined {
		if (row.status === null) return 'just to read';
		return next.includes(row.id) ? 'lesson next' : undefined;
	}
</script>

<Band
	title={show === 'all' ? 'Grammar' : TITLES[show]}
	note={show === 'all' ? `${counted(every)} learned` : `${counted(every)} grammar points`}
/>
<Content>
	<Stack>
		{#if show === 'all' && relearned}
			<Text>Some grammar you have learned still has its lesson waiting in Today, under Lessons, marked lesson next.</Text>
		{/if}
		{#if show === 'all' || show === 'learned'}<MarkKey unmet={show === 'all'} />{/if}
		<Stack gap="tight">
			{#each sections as section (section.title)}
				<Fold title={section.title} note={counted(section.rows)} open={opened(section)}>
					<Entries set="forms" pairs entries={section.rows.map((row) => entry(row, note(row)))} />
				</Fold>
			{/each}
		</Stack>
	</Stack>
	{#snippet actions()}
		<Key shortcut="Escape" onpress={onback}>Back</Key>
	{/snippet}
</Content>
