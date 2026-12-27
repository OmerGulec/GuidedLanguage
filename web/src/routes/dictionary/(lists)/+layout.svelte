<script lang="ts">
	import { page } from '$app/state';
	import type { Snippet } from 'svelte';

	import Front from '../../../features/dictionary/Front.svelte';
	import { listHref } from '../../../features/dictionary/wording';
	import Facing from '../../../ui/Facing.svelte';
	import { phone } from '../../../ui/narrow';

	let { children }: { children: Snippet } = $props();

	const FRONT = '/dictionary';
	const front = $derived(page.url.pathname === FRONT);
	const open = $derived(page.url.pathname + page.url.search);
	// Beside the front stands all the grammar until a list is chosen; a phone shows nothing beside it.
	const beside = $derived(front ? listHref('grammar', 'all') : open);
	const current = $derived(phone.current ? undefined : beside);
</script>

<Facing first={front ? 'left' : 'right'}>
	{#snippet left()}<Front {current} />{/snippet}
	{#snippet right()}{@render children()}{/snippet}
</Facing>
