<script lang="ts">
	import Link from './Link.svelte';
	import Text from './Text.svelte';

	interface Props {
		/** Whether the word can be chosen to be learned: it can, it was, or no dictionary says what it
		 * means; or it is in Latin letters, which count as known. */
		offered: 'learnable' | 'chosen' | 'unlisted' | 'latin';
		onlearn: () => void;
		/** Takes the choice back. */
		onleave: () => void;
		onknow: () => void;
	}

	let { offered, onlearn, onleave, onknow }: Props = $props();
</script>

{#if offered === 'chosen'}
	<Text>You chose to learn this. It will come with your new words.</Text>
	<Link onpress={onleave}>Don't learn this</Link>
{:else if offered === 'learnable'}
	<Link note="It comes first among your new words, from tomorrow." onpress={onlearn}>Learn this</Link>
{:else if offered === 'unlisted'}
	<Text>No dictionary here has it, so it can't be learned.</Text>
{/if}
{#if offered === 'latin'}
	<Text>Words in Latin letters count as known: there is nothing to learn.</Text>
{:else}
	<Link note="You skip learning it. A review within three weeks will check it." onpress={onknow}>
		I know this
	</Link>
{/if}
