<script lang="ts">
	import { page } from '$app/state';
	import type { Snippet } from 'svelte';

	import Front from '../../../features/dictionary/Front.svelte';
	import { listHref } from '../../../features/dictionary/wording';
	import Facing from '../../../ui/Facing.svelte';

	let { children }: { children: Snippet } = $props();

	const FRONT = '/dictionary';
	const front = $derived(page.url.pathname === FRONT);
	// Beside the front stands all the grammar until a list is chosen.
	const current = $derived(front ? listHref('grammar', 'all') : page.url.pathname + page.url.search);
</script>

<Facing first={front ? 'left' : 'right'}>
	{#snippet left()}<Front {current} />{/snippet}
	{#snippet right()}{@render children()}{/snippet}
</Facing>
