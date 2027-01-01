<script lang="ts">
	import Japanese from './Japanese.svelte';
	import Printed from './Printed.svelte';
	import { within, type Span } from './spans';

	const BETWEEN = '・';

	interface Ruby extends Span {
		kana: string;
	}

	/** What a grammar point looks like, large. One of several forms is set smaller, and breaks between
	 * them and not inside one. */
	let { text, ruby }: { text: string; ruby: Ruby[] } = $props();

	const forms = $derived.by(() => {
		let start = 0;
		return text.split(BETWEEN).map((form, n, { length }) => {
			const end = start + form.length + (n < length - 1 ? BETWEEN.length : 0);
			const found = { text: text.slice(start, end), ruby: within(ruby, start, end) };
			start = end;
			return found;
		});
	});
	const longest = $derived(Math.max(...forms.map((form) => form.text.length)));
</script>

<Japanese size={forms.length > 1 ? 'forms' : 'word'} letters={longest}
	>{#each forms as form, n (n)}<span><Printed {...form} /></span>{/each}</Japanese
>

<style>
	span {
		display: inline-block;
	}
</style>
