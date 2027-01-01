<script lang="ts">
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { oftenMissed, type OftenMissed } from '../../api/client';
	import { back } from '../../ui/back';
	import Content from '../../ui/Content.svelte';
	import { keptPlace } from '../../ui/kept.svelte';
	import Waiting from '../../ui/Waiting.svelte';
	import Often from './Often.svelte';

	let rows = $state<OftenMissed[] | null>(null);

	onMount(async () => {
		rows = (await answered(oftenMissed())) ?? null;
	});

	keptPlace('often missed', () => rows !== null);
</script>

{#if rows !== null}
	<Often {rows} onback={() => back('/dictionary')} />
{:else}
	<Content><Waiting>One moment…</Waiting></Content>
{/if}
