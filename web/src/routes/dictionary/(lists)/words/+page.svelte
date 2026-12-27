<script lang="ts">
	import { page } from '$app/state';

	import { asked } from '../../../../features/dictionary/wording';
	import WordList from '../../../../features/dictionary/WordList.svelte';
</script>

<WordList show={asked(page.url.searchParams.get('show'))} />
