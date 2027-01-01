<script lang="ts">
	import { snapshot } from '$app/navigation';
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { dictionary, search, type Found, type Overview } from '../../api/client';
	import Content from '../../ui/Content.svelte';
	import { keptPlace } from '../../ui/kept.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import Menu from './Menu.svelte';
	import { tooLong } from './wording';

	/** The list open beside it, where there is one. */
	let { current }: { current?: string | undefined } = $props();

	// Long enough that a word typed at speed asks once.
	const PAUSE = 150;

	let overview = $state<Overview | null>(null);
	let typed = $state('');
	let found = $state<{ typed: string; rows: Found } | null>(null);

	onMount(async () => {
		overview = (await answered(dictionary())) ?? null;
	});

	$effect(() => {
		const wanted = typed.trim();
		if (wanted === '' || tooLong(typed) !== null) {
			found = null;
			return;
		}
		let stale = false;
		const asking = setTimeout(async () => {
			const rows = await answered(search(wanted));
			if (rows !== undefined && !stale) found = { typed: wanted, rows };
		}, PAUSE);
		return () => {
			stale = true;
			clearTimeout(asking);
		};
	});

	snapshot({ id: 'search', capture: () => typed, restore: (left) => (typed = left) });
	keptPlace('front', () => {
		const searched = typed.trim() !== '' && tooLong(typed) === null;
		return overview !== null && (!searched || found !== null);
	});
</script>

{#if overview !== null}
	<Menu {overview} bind:typed {found} {current} />
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
