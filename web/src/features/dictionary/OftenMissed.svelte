<script lang="ts">
	import { onMount } from 'svelte';

	import { answered } from '../../api/answered';
	import { oftenMissed, type OftenMissed } from '../../api/client';
	import { back } from '../../ui/back';
	import { keptPlace } from '../../ui/kept.svelte';
	import Often from './Often.svelte';

	let rows = $state<OftenMissed[] | null>(null);

	onMount(async () => {
		rows = (await answered(oftenMissed())) ?? null;
	});

	keptPlace('often missed', () => rows !== null);
</script>

{#if rows !== null}<Often {rows} onback={() => back('/dictionary')} />{/if}
