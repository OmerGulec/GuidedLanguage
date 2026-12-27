<script lang="ts">
	import { onMount } from 'svelte';

	import { oftenMissed, type OftenMissed } from '../../api/client';
	import { back } from '../../ui/back';
	import { answered } from './answered';
	import { keptPlace } from './kept.svelte';
	import Often from './Often.svelte';

	let rows = $state<OftenMissed[] | null>(null);

	onMount(async () => {
		rows = (await answered(oftenMissed())) ?? null;
	});

	keptPlace('often missed', () => rows !== null);
</script>

{#if rows !== null}<Often {rows} onback={() => back('/dictionary')} />{/if}
