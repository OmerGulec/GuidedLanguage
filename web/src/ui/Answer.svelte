<script lang="ts">
	interface Props {
		label: string;
		/** How to type in it, said while nothing is; null once that is known. */
		hint: string | null;
		value: string;
		/** What takes the place of the text typed so far. */
		convert: (text: string) => string;
		/** Enter, or the key a phone's keyboard has for it. */
		onenter: () => void;
	}

	let { label, hint, value = $bindable(), convert, onenter }: Props = $props();

	let field = $state<HTMLInputElement>();
	// Empty as it opens, and again for another try: either way the next letter goes in it.
	$effect(() => {
		if (value === '') field?.focus();
	});

	function oninput(event: Event & { currentTarget: HTMLInputElement }): void {
		const typed = event.currentTarget;
		// A Japanese keyboard turns its own letters into kana.
		if (event instanceof InputEvent && event.isComposing) {
			value = typed.value;
			return;
		}
		// Only up to the cursor, where a letter may still wait for the next.
		const cursor = typed.selectionStart ?? typed.value.length;
		const before = convert(typed.value.slice(0, cursor));
		typed.value = before + typed.value.slice(cursor);
		typed.setSelectionRange(before.length, before.length);
		value = typed.value;
	}

	function onsubmit(event: SubmitEvent): void {
		event.preventDefault();
		onenter();
	}
</script>

<form {onsubmit}>
	<label>
		<span>{label}</span>
		<input
			type="text"
			lang="ja"
			enterkeyhint="go"
			autocomplete="off"
			autocapitalize="off"
			spellcheck="false"
			bind:this={field}
			{value}
			{oninput}
		/>
	</label>
	{#if hint !== null}<small>{value === '' ? hint : ''}</small>{/if}
</form>

<style>
	form,
	label {
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
		width: 100%;
		max-width: 24rem;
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
		background: var(--paper);
		color: var(--ink);
		font-family: var(--mincho);
		font-size: var(--type-title);
	}

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	/* Its line stays while something is typed, so nothing below it moves. */
	small {
		min-height: 1.5em;
		font-size: var(--type-small);
	}
</style>
