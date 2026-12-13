<script lang="ts">
	import Labelled from './Labelled.svelte';

	interface Props {
		label: string;
		note?: string;
		checked: boolean;
		onchange: (checked: boolean) => void;
	}

	let { label, note, checked, onchange }: Props = $props();
</script>

<Labelled {label} {note}>
	{#snippet control()}
		<input type="checkbox" {checked} onchange={(event) => onchange(event.currentTarget.checked)} />
	{/snippet}
</Labelled>
