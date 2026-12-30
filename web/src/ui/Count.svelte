<script lang="ts" module>
	/** So many of something, and the list of them. */
	export interface Count {
		amount: number;
		/** None where what it counts can't be listed. */
		href?: string | undefined;
	}
</script>

<script lang="ts">
	interface Props extends Count {
		/** What is counted, for whoever hears the number and does not see where it stands. */
		of?: string | undefined;
		/** The list open beside it, where there is one. */
		current?: string | undefined;
	}

	let { amount, href, of, current }: Props = $props();

	const said = $derived(amount.toLocaleString('en'));
</script>

<!-- A number that opens the list of what it counts, while it counts anything. -->
{#if href === undefined || amount === 0}
	{said}
{:else}
	<a
		{href}
		aria-label={of === undefined ? undefined : `${said} ${of}: see them`}
		aria-current={href === current ? 'page' : undefined}>{said}</a
	>
{/if}

<style>
	a {
		padding: var(--space-2) 0;
		color: var(--ink);
		font-weight: 700;
		text-decoration: underline;
		text-decoration-thickness: 1px;
		text-underline-offset: 4px;
	}

	a:hover {
		color: var(--ink-hover);
	}

	a[aria-current] {
		padding: 0.1em 0.4em 0.2em;
		background: var(--ink);
		color: var(--paper);
		text-decoration: none;
	}

	a:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}
</style>
