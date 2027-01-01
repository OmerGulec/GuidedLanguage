<script lang="ts">
	import { goto } from '$app/navigation';

	import { signIn } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import { Busy } from '../../ui/busy.svelte';
	import Content from '../../ui/Content.svelte';
	import Field from '../../ui/Field.svelte';
	import Key from '../../ui/Key.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Stack from '../../ui/Stack.svelte';

	let email = $state('');
	let password = $state('');
	let refused = $state(false);
	const busy = new Busy();

	async function submit(event: SubmitEvent): Promise<void> {
		event.preventDefault();
		const outcome = await busy.during(() => signIn(email, password));
		if (outcome === 'refused') {
			refused = true;
			return;
		}
		await goto('/');
	}
</script>

<!-- A browser that has been signed in here opens on this screen, also for somebody new to it. -->
<Band title="Sign in" link={{ name: 'New here?', href: '/start' }} />
<form onsubmit={submit}>
	<Content>
		<Stack narrow>
			{#if refused}
				<Notice>No account has that email and password.</Notice>
			{/if}
			<Field first label="Email" type="email" autocomplete="email" bind:value={email} />
			<Field
				label="Password"
				type="password"
				autocomplete="current-password"
				bind:value={password}
			/>
		</Stack>
		{#snippet actions()}
			<Key submit disabled={busy.now}>Sign in</Key>
		{/snippet}
	</Content>
</form>
