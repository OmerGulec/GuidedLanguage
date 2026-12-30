<script lang="ts">
	import { page } from '$app/state';

	import Today from '../features/today/Today.svelte';
	import { asked } from '../features/today/wording';
</script>

<Today open={asked(page.url.searchParams)} />
