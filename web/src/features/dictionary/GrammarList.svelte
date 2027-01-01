<script lang="ts">
	import { answered } from '../../api/answered';
	import {
		grammarList,
		type GrammarList,
		type GrammarSection,
		type Show
	} from '../../api/client';
	import { back } from '../../ui/back';
	import Content from '../../ui/Content.svelte';
	import { KeptFolds, keptPlace } from '../../ui/kept.svelte';
	import { phone } from '../../ui/narrow';
	import Waiting from '../../ui/Waiting.svelte';
	import Course from './Course.svelte';

	interface Props {
		show: Show;
		/** Whether it is only shown beside the front, and so has no way back. */
		beside?: boolean;
	}

	let { show, beside = false }: Props = $props();

	let found = $state<{ show: Show; list: GrammarList } | null>(null);

	$effect(() => {
		const asked = show;
		void answered(grammarList(asked)).then((list) => {
			if (list !== undefined && asked === show) found = { show: asked, list };
		});
	});

	const folds = new KeptFolds('grammar');
	keptPlace('grammar', () => found?.show === show);

	/** A phone has room for the section the learner is in, where a list runs through the course. */
	function atFirst(section: GrammarSection, list: GrammarList): boolean {
		if (!phone.current || (show !== 'all' && show !== 'coming')) return true;
		const here = list.sections.filter(({ current }) => current);
		return here.length === 0 ? section === list.sections[0] : here.includes(section);
	}
</script>

{#if found !== null}
	{@const list = found.list}
	<Course
		show={found.show}
		sections={list.sections}
		next={list.next}
		cameAlong={list.came_along}
		open={(section) => folds.open(section.title, atFirst(section, list))}
		onturn={(section, open) => folds.turn(section.title, open)}
		onback={beside ? undefined : () => back('/dictionary')}
	/>
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
