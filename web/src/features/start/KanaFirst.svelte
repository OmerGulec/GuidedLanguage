<script lang="ts">
	import { back } from '../../ui/back';
	import Band from '../../ui/Band.svelte';
	import Bilingual from '../../ui/Bilingual.svelte';
	import Content from '../../ui/Content.svelte';
	import Key from '../../ui/Key.svelte';
	import Stack from '../../ui/Stack.svelte';
	import Text from '../../ui/Text.svelte';
	import Newcomer from './Newcomer.svelte';
</script>

<Newcomer>
	<Band title="Learn hiragana and katakana first" />
	<Content>
		<Stack>
			<Text>
				This app prints how a word is read in these letters, so without them you can't follow it.
			</Text>
			<Text>
				<Bilingual
					text="Any app, book or chart for them will do. Come back when you can read ねこ and テレビ without looking anything up."
				/>
			</Text>
		</Stack>
		{#snippet actions()}
			<Key shortcut="Escape" onpress={() => back('/start')}>Back</Key>
		{/snippet}
	</Content>
</Newcomer>
