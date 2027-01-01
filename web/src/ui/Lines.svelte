<script lang="ts">
	import Bilingual from './Bilingual.svelte';
	import { typedFirst } from './keyboard';

	interface Props {
		label: string;
		/** What may be put in it, said under it. */
		note: string;
		value: string;
		/** Whether it takes what is typed as the screen opens. */
		first?: boolean;
	}

	/** A box for many lines, typed or pasted. */
	let { label, note, value = $bindable(), first = false }: Props = $props();

	const id = $props.id();
</script>

<div>
	<label>
		<span>{label}</span>
		<textarea
			rows="8"
			autocomplete="off"
			autocapitalize="off"
			spellcheck="false"
			aria-describedby={id}
			bind:value
			{@attach first && typedFirst}
		></textarea>
	</label>
	<small {id}><Bilingual text={note} /></small>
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

	span {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	textarea {
		box-sizing: border-box;
		width: 100%;
		padding: var(--space-2) var(--space-3);
		border: var(--rule-light) solid var(--ink);
		border-radius: 0;
		background: var(--paper);
		color: var(--ink);
		font-family: var(--mincho);
		font-size: var(--type-body);
		line-height: 1.6;
		resize: vertical;
	}

	textarea:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	small {
		font-size: var(--type-small);
	}
</style>
