<script lang="ts" generics="T extends string">
	import Labelled from './Labelled.svelte';

	interface Option {
		value: T;
		label: string;
		note?: string;
	}

	interface Props {
		legend: string;
		/** Said of every option at once, under the legend. */
		note?: string;
		options: Option[];
		value: T;
		onchange: (value: T) => void;
	}

	let { legend, note, options, value, onchange }: Props = $props();

	const name = $props.id();
</script>

<fieldset>
	<legend>{legend}</legend>
	{#if note !== undefined}<p>{note}</p>{/if}
	{#each options as option (option.value)}
		<Labelled label={option.label} note={option.note}>
			{#snippet control()}
				<input
					type="radio"
					{name}
					value={option.value}
					checked={option.value === value}
					onchange={() => onchange(option.value)}
				/>
			{/snippet}
		</Labelled>
	{/each}
</fieldset>

<style>
	fieldset {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		min-width: 0;
		margin: 0;
		padding: 0;
		border: 0;
	}

	legend {
		padding: 0;
		margin-bottom: var(--space-1);
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	p {
		margin: 0 0 var(--space-2);
		max-width: 38em;
		font-size: var(--type-small);
	}
</style>
