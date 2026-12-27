<script lang="ts">
	import Link from './Link.svelte';
	import Text from './Text.svelte';

	interface Props {
		/** Whether the word can be chosen to be learned: it can, it was, as many wait as may, or no
		 * sentence teaches it yet. */
		offered: 'learnable' | 'chosen' | 'full' | 'unteachable';
		onlearn: () => void;
		onknow: () => void;
	}

	let { offered, onlearn, onknow }: Props = $props();
</script>

{#if offered === 'chosen'}
	<Text>You chose to learn this. It will come with your new words.</Text>
{:else if offered === 'learnable'}
	<Link note="It comes first among your new words, from tomorrow." onpress={onlearn}>Learn this</Link>
{:else if offered === 'full'}
	<Text>Twenty words you chose are waiting to be learned.</Text>
{/if}
<Link note="You skip learning it. A review within three weeks will check it." onpress={onknow}>
	I know this
</Link>
