<script lang="ts">
	interface Props {
		label: string;
		value: string;
		type?: 'text' | 'email' | 'password';
		autocomplete?: 'email' | 'current-password' | 'new-password';
		/** What to know before filling it in, said under it. */
		note?: string;
		/** What is wrong with what is in it; null for nothing. */
		wrong?: string | null;
		/** Called once the learner leaves it changed. */
		onleave?: () => void;
	}

	let {
		label,
		value = $bindable(),
		type = 'text',
		autocomplete,
		note,
		wrong = null,
		onleave
	}: Props = $props();

	const id = $props.id();
</script>

<div>
	<label>
		<span>{label}</span>
		<input
			{type}
			{autocomplete}
			required
			aria-invalid={wrong !== null}
			aria-describedby={`${id}-note ${id}-wrong`}
			bind:value
			onchange={() => onleave?.()}
		/>
	</label>
	{#if note !== undefined}<small id={`${id}-note`}>{note}</small>{/if}
	<small id={`${id}-wrong`} role="alert">{wrong ?? ''}</small>
</div>

<style>
	div,
	label {
		display: flex;
		flex-direction: column;
		gap: var(--space-1);
	}

	span {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	input {
		box-sizing: border-box;
		width: 100%;
		min-height: var(--tap-height);
		padding: 0 var(--space-3);
		border: var(--rule-light) solid var(--ink);
		border-radius: 0;
		background: var(--paper);
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-body);
	}

	input:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 2px;
	}

	small {
		font-size: var(--type-small);
	}

	small:empty {
		display: none;
	}

	[role='alert'] {
		font-weight: 700;
	}
</style>
