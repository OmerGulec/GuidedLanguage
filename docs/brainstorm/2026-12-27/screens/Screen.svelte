<script lang="ts">
	import Layout from '/src/routes/+layout.svelte';
	import Study from '/src/features/study/Study.svelte';
	import Today from '/src/features/today/Today.svelte';

	let { part }: { part: 'today' | 'lessons' | 'reviews' | 'new' } = $props();
</script>

<Layout>
	{#if part === 'today'}<Today />{:else}<Study {part} />{/if}
</Layout>
