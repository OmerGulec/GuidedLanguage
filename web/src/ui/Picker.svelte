<script lang="ts">
	import Label from './Label.svelte';
	import { shortcut } from './shortcut';

	interface Props {
		label: string;
		choices: string[];
		/** Whether the choices are in Japanese. */
		japanese: boolean;
		picked: string | undefined;
		/** Whether the choice is to be made now: the number keys pick here, and only here. */
		open: boolean;
		onpick: (choice: string) => void;
	}

	let { label, choices, japanese, picked, open, onpick }: Props = $props();

	// On a phone the next list may lie below the keys.
	let group = $state<HTMLElement>();
	$effect(() => {
		if (open) group?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
	});

	function onkeydown(event: KeyboardEvent): void {
		if (!open) return;
		choices.forEach((choice, n) => shortcut(String(n + 1), () => onpick(choice))(event));
	}
</script>

<svelte:window {onkeydown} />

<div class="picker" role="group" aria-label={label} bind:this={group}>
	<Label>{label}</Label>
	<div class="choices">
		{#each choices as choice, n (choice)}
			<button
				type="button"
				class:picked={choice === picked}
				aria-pressed={choice === picked}
				disabled={!open}
				onclick={() => onpick(choice)}
			>
				<kbd>{n + 1}</kbd><span lang={japanese ? 'ja' : undefined}>{choice}</span>
			</button>
		{/each}
	</div>
</div>

<style>
	.picker {
		flex: 1 1 0;
		min-width: 0;
		max-width: 34rem;
	}

	.choices {
		display: flex;
		flex-direction: column;
		margin-top: var(--space-2);
		border-top: var(--rule-light) solid var(--ink);
	}

	button {
		display: flex;
		align-items: center;
		gap: var(--space-4);
		min-height: var(--key-height);
		padding: var(--space-1) var(--space-3);
		border: 0;
		border-bottom: var(--rule-light) solid var(--ink);
		border-radius: 0;
		background: none;
		color: var(--ink);
		font-family: var(--serif);
		font-size: var(--type-lead);
		text-align: left;
		cursor: pointer;
	}

	button:hover:enabled {
		background: var(--paper-hover);
	}

	button:disabled {
		opacity: 0.5;
		cursor: default;
	}

	button.picked {
		opacity: 1;
		background: var(--ink);
		color: var(--paper);
	}

	button:focus-visible {
		outline: 2px solid var(--ink);
		outline-offset: 3px;
	}

	[lang='ja'] {
		font-family: var(--mincho);
	}

	kbd {
		padding: 0 0.4em 0.1em;
		border: 1px solid currentColor;
		font-family: var(--serif);
		font-size: var(--type-small);
	}

	/* A hint only where a keyboard is in use. */
	@media (hover: none) {
		kbd {
			display: none;
		}
	}

	@media (max-width: 640px) {
		.picker {
			flex-basis: 100%;
			scroll-margin-bottom: calc(var(--key-height) + var(--space-5));
		}

		button {
			min-height: var(--tap-height);
			font-size: var(--type-label);
		}
	}
</style>
