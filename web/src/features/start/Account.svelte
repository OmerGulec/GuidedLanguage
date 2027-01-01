<script lang="ts">
	import { goto } from '$app/navigation';

	import { signUp } from '../../api/client';
	import Band from '../../ui/Band.svelte';
	import { Busy } from '../../ui/busy.svelte';
	import Content from '../../ui/Content.svelte';
	import Field from '../../ui/Field.svelte';
	import Key from '../../ui/Key.svelte';
	import Link from '../../ui/Link.svelte';
	import Notice from '../../ui/Notice.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Newcomer from './Newcomer.svelte';
	import { EMAIL_TAKEN, PASSWORDS_DIFFER } from './wording';

	let email = $state('');
	let password = $state('');
	let again = $state('');
	let taken = $state(false);
	const busy = new Busy();
	// Said once both are typed, and until they are the same.
	let compared = $state(false);
	const differ = $derived(compared && password !== again);

	function compare(): void {
		compared = again !== '' && password !== again;
	}

	async function submit(event: SubmitEvent): Promise<void> {
		event.preventDefault();
		compare();
		if (differ) return;
		taken = (await busy.during(() => signUp(email, password))) === 'taken';
		if (!taken) await goto('/start/words', { replace: true });
	}
</script>

<Newcomer>
	<Band title="Make an account" note="1 of 2" />
	<form onsubmit={submit}>
		<Content>
			<Stack narrow>
				<Text>
					It keeps your words and answers, so that your phone and your computer go on from the same
					place.
				</Text>
				{#if taken}
					<Notice>{EMAIL_TAKEN} <Link href="/sign-in">Sign in</Link></Notice>
				{/if}
				<Field
					first
					label="Email"
					type="email"
					autocomplete="email"
					note="Only to sign in. Nothing is sent to it."
					bind:value={email}
					onleave={() => (taken = false)}
				/>
				<Field
					label="Password"
					type="password"
					autocomplete="new-password"
					note="Keep it somewhere, since it can't be mailed to you."
					bind:value={password}
					onleave={compare}
				/>
				<Field
					label="Password again"
					type="password"
					autocomplete="new-password"
					wrong={differ ? PASSWORDS_DIFFER : null}
					bind:value={again}
					onleave={compare}
				/>
			</Stack>
			{#snippet actions()}
				<Key submit disabled={busy.now}>Continue</Key>
			{/snippet}
		</Content>
	</form>
</Newcomer>
