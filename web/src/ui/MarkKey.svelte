<script lang="ts">
	import Mark, { MARK_NAMES, type Standing } from './Mark.svelte';

	const MARKED: Standing[] = ['held', 'fading', 'missed'];

	/** Whether the list holds what was not met yet, which has no mark. */
	let { unmet = false }: { unmet?: boolean } = $props();
</script>

<!-- What the marks of a list say. A wide screen has them in the table beside the list. -->
<p>
	{#each MARKED as standing (standing)}
		<span><Mark {standing} />{MARK_NAMES[standing]}</span>
	{/each}
	{#if unmet}<span>No mark: not met yet</span>{/if}
</p>

<style>
	p {
		display: none;
		margin: 0;
		font-size: var(--type-small);
	}

	@media (max-width: 640px) {
		p {
			display: flex;
			flex-wrap: wrap;
			gap: 0 var(--space-4);
		}
	}
</style>
