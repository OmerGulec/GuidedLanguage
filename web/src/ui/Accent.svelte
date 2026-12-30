<script lang="ts">
	import Japanese from './Japanese.svelte';
	import Pitch from './Pitch.svelte';

	interface Props {
		reading: string;
		/** The last mora said high, 0 where the voice never drops; null where it is not known. */
		accent: number | null;
	}

	let { reading, accent }: Props = $props();
</script>

<Japanese size="title"><Pitch {reading} {accent} /></Japanese>
