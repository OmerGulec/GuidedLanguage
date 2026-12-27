<script lang="ts">
	import Link from './Link.svelte';

	interface Props {
		label: string;
		/** What may be typed, said while nothing is. */
		hint: string;
		/** How many letters may be typed. */
		longest: number;
		value: string;
	}

	let { label, hint, longest, value = $bindable() }: Props = $props();
</script>

<div>
	<label>
		<span>{label}</span>
		<input
			type="search"
			maxlength={longest}
			autocomplete="off"
			autocapitalize="off"
			spellcheck="false"
			bind:value
		/>
	</label>
	{#if value === ''}
		<small>{hint}</small>
	{:else}
		<Link onpress={() => (value = '')}>Clear</Link>
	{/if}
</div>

<style>
	div,
	label {
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
		width: 100%;
		max-width: 34rem;
	}

	div {
		align-items: flex-start;
	}

	span {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	input {
		box-sizing: border-box;
		width: 100%;
		min-height: var(--key-height);
		padding: 0 var(--space-3);
		border: var(--rule-light) solid var(--ink);
		border-radius: 0;
		appearance: none;
		background: var(--paper);
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-lead);
	}

	/* Clear is said in words, the same in every browser. */
	input::-webkit-search-cancel-button {
		display: none;
	}

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	small {
		font-size: var(--type-small);
	}
</style>
