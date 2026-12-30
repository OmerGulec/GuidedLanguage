<script lang="ts">
	import { COPY, type AnswersKept } from '../../api/client';
	import Link from '../../ui/Link.svelte';
	import Section from '../../ui/Section.svelte';
	import Text from '../../ui/Text.svelte';
	import { answers, copied } from './wording';

	let { kept }: { kept: AnswersKept } = $props();

	let saved = $state<string | null>(null);
</script>

<Section title="Your answers">
	<Text>{answers(kept.total, kept.brought_along)}</Text>
	<Link
		href={COPY}
		download
		note={copied(saved ?? kept.last_copy)}
		onpress={() => (saved = new Date().toISOString())}
	>
		Save a copy
	</Link>
</Section>
