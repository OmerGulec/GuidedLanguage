<script lang="ts">
	import Mark, { MARK_NAMES, type Standing } from './Mark.svelte';

	const MARKED: Standing[] = ['held', 'fading', 'missed'];

	interface Props {
		/** Whether the list holds what was not met yet, which has no mark. */
		unmet?: boolean;
		/** Whether to say it on a wide screen too, where the table beside a list does. */
		wide?: boolean;
	}

	let { unmet = false, wide = false }: Props = $props();
</script>

<!-- What the marks of a list say. -->
<p class:wide>
	{#each MARKED as standing (standing)}
		<span><Mark {standing} />{MARK_NAMES[standing]}</span>
	{/each}
	{#if unmet}<span>No mark: not met yet</span>{/if}
</p>

<style>
	p {
		display: flex;
		flex-wrap: wrap;
		gap: 0 var(--space-4);
		margin: 0;
		font-size: var(--type-small);
	}

	@media (min-width: 641px) {
		p:not(.wide) {
			display: none;
		}
	}
</style>
