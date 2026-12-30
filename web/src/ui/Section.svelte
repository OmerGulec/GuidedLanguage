<script lang="ts">
	import type { Snippet } from 'svelte';

	interface Props {
		title: string;
		/** Names it in the address, for a link that leads to it. */
		id?: string;
		children: Snippet;
		/** What the section's choices look like: beside them on a wide screen, before them on a
		 * phone. */
		example?: Snippet;
	}

	let { title, id, children, example }: Props = $props();
</script>

<section {id} class:beside={example !== undefined}>
	<h2>{title}</h2>
	<div class="choices">{@render children()}</div>
	{#if example !== undefined}<aside>{@render example()}</aside>{/if}
</section>

<style>
	section {
		display: flex;
		flex-direction: column;
		gap: var(--space-4);
		width: 100%;
	}

	h2 {
		margin: 0;
		font-size: var(--type-lead);
		font-weight: 700;
		line-height: 1.2;
	}

	.choices {
		display: flex;
		flex-direction: column;
		align-items: flex-start;
		gap: var(--space-4);
		min-width: 0;
	}

	.beside {
		display: grid;
		grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
		gap: var(--space-4) var(--space-6);
		align-items: start;
	}

	.beside h2 {
		grid-column: 1 / -1;
	}

	aside {
		position: sticky;
		top: var(--space-4);
	}

	@media (max-width: 640px) {
		.beside {
			grid-template-columns: minmax(0, 1fr);
		}

		aside {
			position: static;
			grid-row: 2;
		}
	}
</style>
