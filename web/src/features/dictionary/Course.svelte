<script lang="ts">
	import type { GrammarRow, GrammarSection, Show } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Entries from '../../ui/Entries.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import MarkKey from '../../ui/MarkKey.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import { CAME_ALONG, counted, entry, TITLES } from './wording';

	interface Props {
		show: Show;
		/** The sections with their rows that the list shows. */
		sections: GrammarSection[];
		/** The lessons that come up next. */
		next: string[];
		/** Whether it holds learned grammar that has yet to have its lesson. */
		cameAlong: boolean;
		open: (section: GrammarSection) => boolean;
		onturn: (section: GrammarSection, open: boolean) => void;
		/** Undefined where the list is only shown beside the front. */
		onback?: (() => void) | undefined;
	}

	let { show, sections, next, cameAlong, open, onturn, onback }: Props = $props();

	const every = $derived(sections.flatMap((section) => section.rows));

	const asked = (rows: GrammarRow[]) => rows.filter((row) => row.standing !== null);

	/** How many were learned of those that are ever asked. */
	function progress(rows: GrammarRow[]): string {
		const learned = asked(rows).filter((row) => row.standing !== 'coming');
		return `${learned.length} of ${asked(rows).length}`;
	}

	function note(row: GrammarRow): string | undefined {
		if (row.standing === null) return 'just to read';
		return next.includes(row.id) ? 'lesson next' : undefined;
	}
</script>

<Band
	title={show === 'all' ? 'Grammar' : TITLES[show]}
	note={show === 'all' ? `${progress(every)} learned` : counted(every.length, 'grammar point')}
/>
<Content>
	<Stack>
		{#if cameAlong}<Text>{CAME_ALONG}</Text>{/if}
		{#if show === 'all' || show === 'learned'}<MarkKey unmet={show === 'all'} />{/if}
		<Stack gap="tight" wide>
			{#each sections as section (section.title)}
				<Fold
					title={section.title}
					note={show === 'all' ? progress(section.rows) : String(section.rows.length)}
					open={open(section)}
					onturn={(turned) => onturn(section, turned)}
				>
					<Entries set="forms" pairs entries={section.rows.map((row) => entry(row, note(row)))} />
				</Fold>
			{/each}
		</Stack>
	</Stack>
	{#snippet actions()}
		{#if onback !== undefined}<Key shortcut="Escape" onpress={onback}>Back</Key>{/if}
	{/snippet}
</Content>
