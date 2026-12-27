<script lang="ts">
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Stack from '../../ui/Stack.svelte';
	import type { CourseSection } from './answers';
	import { entry } from './wording';

	interface Props {
		sections: CourseSection[];
		/** The lessons that come up next. */
		next: string[];
		/** The sections that start open. */
		opened: (section: CourseSection) => boolean;
	}

	let { sections, next, opened }: Props = $props();

	const learned = (rows: CourseSection['rows']): number =>
		rows.filter((row) => row.status !== 'to come').length;
	const every = $derived(sections.flatMap((section) => section.rows));
</script>

<Band title="Grammar" note="{learned(every)} of {every.length} learned" />
<Content>
	<Stack gap="tight">
		{#each sections as section (section.title)}
			<Fold
				title={section.title}
				note="{learned(section.rows)} of {section.rows.length}"
				open={opened(section)}
			>
				<Entries
					set="forms"
					columns
					entries={section.rows.map((row) =>
						entry(row, true, next.includes(row.id) ? 'next' : undefined)
					)}
				/>
			</Fold>
		{/each}
	</Stack>
</Content>
