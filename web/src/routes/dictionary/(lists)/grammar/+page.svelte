<script lang="ts">
	import { page } from '$app/state';

	import GrammarList from '../../../../features/dictionary/GrammarList.svelte';
	import { asked } from '../../../../features/dictionary/wording';
</script>

<GrammarList show={asked(page.url.searchParams.get('show'))} />
