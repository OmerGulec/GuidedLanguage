<script lang="ts" module>
	/** How well something is held, as a teacher marks it: ○ right, △ half right, × wrong. */
	export type Standing = 'held' | 'fading' | 'missed' | 'to come';

	const MARKS: Record<Standing, string> = { held: '○', fading: '△', missed: '×', 'to come': '' };
	export const MARK_NAMES: Record<Standing, string> = {
		held: 'Known',
		fading: 'Fading',
		missed: 'Missed last time',
		'to come': 'To come'
	};
</script>

<script lang="ts">
	/** Null keeps the mark's place empty. */
	let { standing }: { standing: Standing | null } = $props();
</script>

{#if standing === null}
	<span></span>
{:else}
	<span class:missed={standing === 'missed'} role="img" aria-label={MARK_NAMES[standing]}
		>{MARKS[standing]}</span
	>
{/if}

<style>
	span {
		display: inline-block;
		width: 1.3em;
		flex: none;
		font-family: var(--mincho);
	}

	.missed {
		color: var(--spot);
	}
</style>
