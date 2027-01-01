<script lang="ts">
	import { goto } from '$app/navigation';

	import Band from '../../ui/Band.svelte';
	import Content from '../../ui/Content.svelte';
	import Japanese from '../../ui/Japanese.svelte';
	import Key from '../../ui/Key.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Newcomer from './Newcomer.svelte';
	import { CAN_YOU_READ } from './wording';
</script>

<Newcomer>
	<Band title="GuidedLanguage" link={{ name: 'Sign in', href: '/sign-in' }} />
	<Content>
		<Stack gap="loose">
			<Stack>
				<Text size="title" bold>Learn to read Japanese</Text>
				<Text>You'll read chats and stories written for Japanese people.</Text>
				<Text>
					Each day the app tells you what to do: learn a few words and some grammar, answer questions
					on what you learned before, then read. It takes about 45 minutes, and there is nothing to
					choose.
				</Text>
				<Text>It has no sound yet, so it won't teach you to listen or speak.</Text>
			</Stack>
			<Stack>
				<Text size="lead" bold>Can you read these out loud?</Text>
				<Japanese size="title">{CAN_YOU_READ}</Japanese>
				<Text>
					They are in hiragana and katakana, the letters that spell Japanese by sound. You need both
					before you start, and the app doesn't teach them.
				</Text>
			</Stack>
		</Stack>
		{#snippet actions()}
			<Key shortcut="Enter" onpress={() => goto('/start/account')}>Yes, I can</Key>
			<Key quiet onpress={() => goto('/start/kana')}>Not yet</Key>
		{/snippet}
	</Content>
</Newcomer>
