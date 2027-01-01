<script lang="ts">
	import '../ui/tokens.css';

	import { afterNavigate } from '$app/navigation';
	import { page } from '$app/state';
	import type { Snippet } from 'svelte';

	import { server } from '../api/answering.svelte';
	import { moved } from '../ui/back';
	import Frame from '../ui/Frame.svelte';
	import Notice from '../ui/Notice.svelte';
	import { scrollDownTo } from '../ui/scrolling';

	let { children }: { children: Snippet } = $props();

	const PLACES = [
		{ name: 'Today', href: '/' },
		{ name: 'Library', href: '/library' },
		{ name: 'Dictionary', href: '/dictionary' },
		{ name: 'You', href: '/you' }
	];

	// Lessons, Reviews and New are steps of the day's work, so they stay under Today.
	const STEPS = ['/lessons', '/reviews', '/new'];
	// What comes before there is a day to go to.
	const ENTRANCES = ['/start', '/sign-in'];
	const place = $derived(`/${page.url.pathname.split('/')[1]}`);
	const current = $derived(STEPS.includes(place) ? '/' : place);

	// A screen opens at its top, also on a phone, where what scrolls stays when the screen changes;
	// one gone back to finds its own place.
	afterNavigate((navigation) => {
		moved(navigation);
		if (navigation.type !== 'enter') scrollDownTo(0);
	});

	// Every failed request ends here, the one place network failures are handled.
	function tell(): void {
		server.fail();
		scrollDownTo(0);
	}
</script>

<svelte:window onunhandledrejection={tell} />

<Frame places={ENTRANCES.includes(place) ? [] : PLACES} {current}>
	{#if server.failed}
		<Notice>
			The server did not answer as expected. Check that it is running, then try again, or reload.
		</Notice>
	{/if}
	{@render children()}
</Frame>
