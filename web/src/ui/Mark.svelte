<script lang="ts" module>
	/** How well something is held, as a teacher marks it: ○ right, △ half right, × wrong. */
	export type Standing = 'known' | 'fading' | 'missed' | 'to come';
</script>

<script lang="ts">
	let { standing }: { standing: Standing } = $props();

	const MARKS: Record<Standing, string> = { known: '○', fading: '△', missed: '×', 'to come': '' };
	const NAMES: Record<Standing, string> = {
		known: 'Known',
		fading: 'Fading',
		missed: 'Missed last time',
		'to come': 'To come'
	};
</script>

<span class:missed={standing === 'missed'} role="img" aria-label={NAMES[standing]}
	>{MARKS[standing]}</span
>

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
