<script lang="ts">
	import type { DayList, Today } from '../../api/client';
	import AnswersKey from '../../ui/AnswersKey.svelte';
	import { back } from '../../ui/back';
	import Band from '../../ui/Band.svelte';
	import Cards from '../../ui/Cards.svelte';
	import Content from '../../ui/Content.svelte';
	import Fold from '../../ui/Fold.svelte';
	import Key from '../../ui/Key.svelte';
	import { KeptFolds } from '../../ui/kept.svelte';
	import { phone } from '../../ui/narrow';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import {
		amount,
		CAME_ALONG,
		covered,
		drawn,
		note,
		type Open,
		partTitle,
		respelled,
		TITLES,
		unnamed
	} from './wording';

	interface Props {
		list: DayList;
		of: Open['of'];
		/** None until the server has said. */
		day: Today | null;
	}

	let { list, of, day }: Props = $props();

	const cards = $derived(list.groups.flatMap((group) => group.cards));
	const some = $derived(cards.some((card) => card.kind === 'covered'));
	const answered = $derived(cards.some((card) => card.answers.length > 0));
	const said = $derived(note(list.show, of));
	const folds = new KeptFolds('today');
</script>

<Band title={TITLES[list.show]} note={amount(list, of, day)} />
<Content actions={phone.current ? keys : undefined}>
	<Stack wide>
		<Stack gap="tight">
			{#if said !== null}<Text>{said}</Text>{/if}
			{#if list.came_along}<Text>{CAME_ALONG}</Text>{/if}
			{#if some}<Text>{covered(list.show)}</Text>{/if}
			{#if answered}<AnswersKey />{/if}
		</Stack>
		{#if list.groups.length > 1 || list.show === 'reviews'}
			<Stack gap="tight" wide>
				{#each list.groups as group (group.name)}
					{@const title = partTitle(group.name, list.show)}
					<Fold
						{title}
						note={group.cards.length.toLocaleString('en')}
						open={folds.open(`${list.show} ${title}`, true)}
						onturn={(open) => folds.turn(`${list.show} ${title}`, open)}
					>
						<Cards cards={group.cards.map(drawn)} />
					</Fold>
				{/each}
			</Stack>
		{:else}
			<Cards cards={cards.map(drawn)} />
		{/if}
		{#if list.respelled > 0}<Text>{respelled(list.respelled)}</Text>{/if}
		{#if list.unnamed > 0}<Text>{unnamed(list.unnamed, cards.length > 0)}</Text>{/if}
	</Stack>
</Content>

{#snippet keys()}
	<Key shortcut="Escape" onpress={() => back('/')}>Back</Key>
{/snippet}
