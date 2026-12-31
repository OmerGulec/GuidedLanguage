<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount, type Snippet } from 'svelte';

	import { settings, SIGNED_OUT } from '../../api/client';

	/** What only somebody who isn't signed in sees; whoever is goes to Today. */
	let { children }: { children: Snippet } = $props();

	let newcomer = $state(false);

	onMount(async () => {
		if ((await settings()) === SIGNED_OUT) newcomer = true;
		else await goto('/', { replace: true });
	});
</script>

{#if newcomer}{@render children()}{/if}
