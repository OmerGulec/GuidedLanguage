<script lang="ts">
	interface Props {
		label: string;
		/** What may be typed, said while nothing is. */
		hint: string;
		value: string;
	}

	let { label, hint, value = $bindable() }: Props = $props();
</script>

<label>
	<span>{label}</span>
	<input type="search" autocomplete="off" autocapitalize="off" spellcheck="false" bind:value />
	{#if value === ''}<small>{hint}</small>{/if}
</label>

<style>
	label {
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
		width: 100%;
		max-width: 34rem;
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

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	small {
		font-size: var(--type-small);
	}
</style>
