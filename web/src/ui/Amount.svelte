<script lang="ts">
	import Labelled from './Labelled.svelte';

	interface Props {
		label: string;
		note?: string;
		value: number;
		min: number;
		max?: number;
		/** Called with a whole number within bounds; anything else puts the old value back. */
		onchange: (value: number) => void;
	}

	let { label, note, value, min, max, onchange }: Props = $props();

	function change(input: HTMLInputElement): void {
		const typed = Number(input.value);
		const within = typed >= min && (max === undefined || typed <= max);
		if (input.value.trim() === '' || !Number.isInteger(typed) || !within) {
			input.value = String(value);
			return;
		}
		onchange(typed);
	}
</script>

<Labelled {label} {note}>
	{#snippet control()}
		<input
			type="number"
			inputmode="numeric"
			{min}
			{max}
			step="1"
			{value}
			onchange={(event) => change(event.currentTarget)}
		/>
	{/snippet}
</Labelled>

<style>
	input {
		box-sizing: border-box;
		flex: none;
		width: 4.5em;
		min-height: var(--tap-height);
		padding: 0 var(--space-2);
		border: var(--rule-light) solid var(--ink);
		border-radius: 0;
		background: var(--paper);
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-body);
		text-align: right;
	}

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}
</style>
