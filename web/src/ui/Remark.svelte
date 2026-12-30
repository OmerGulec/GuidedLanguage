<script lang="ts">
	interface Props {
		label: string;
		value: string;
		/** The most letters it takes. */
		longest: number;
		/** Called once the learner leaves what they typed, if it changed. */
		onchange: (value: string) => void;
	}

	let { label, value, longest, onchange }: Props = $props();
</script>

<!-- A few words the learner may add, or leave out. -->
<label>
	<span>{label}</span>
	<input
		type="text"
		maxlength={longest}
		autocomplete="off"
		{value}
		onchange={(event) => onchange(event.currentTarget.value.trim())}
	/>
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
</style>
