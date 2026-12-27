<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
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
	}

	let { show, sections, next, opened }: Props = $props();

	const every = $derived(sections.flatMap((section) => section.rows));

	/** How many were learned of those that are ever asked; in any other list, how many there are. */
	function counted(rows: GrammarRow[]): string {
		const asked = rows.filter((row) => row.status !== null);
		if (show !== 'all') return String(asked.length);
		return `${asked.filter((row) => row.status !== 'to come').length} of ${asked.length}`;
	}

	function note(row: GrammarRow): string | undefined {
		if (row.status === null) return 'background';
		return next.includes(row.id) ? 'lesson next' : undefined;
	}
</script>

<Band
	title={show === 'all' ? 'Grammar' : TITLES[show]}
	note={show === 'all' ? `${counted(every)} learned` : `${counted(every)} grammar points`}
/>
<Content>
	<Stack>
		{#if show === 'all' || show === 'learned'}<MarkKey />{/if}
		<Stack gap="tight">
			{#each sections as section (section.title)}
				<Fold title={section.title} note={counted(section.rows)} open={opened(section)}>
					<Entries set="forms" pairs entries={section.rows.map((row) => entry(row, note(row)))} />
				</Fold>
			{/each}
		</Stack>
	</Stack>
</Content>
