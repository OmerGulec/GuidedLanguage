<script lang="ts" module>
	/** A day: how much of the whole there is, how much more is nearly there, and the day's work. */
	export interface GrowthDay {
		day: string;
		whole: number;
		nearly: number;
		done: number;
		missed: number;
	}
</script>

<script lang="ts">
	import type { Snippet } from 'svelte';

	import { bars, shareScale, ticks, workScale } from './growth';
	import { phone } from './narrow';

	interface Props {
		/** One after another, none left out. The first is the day before any work, where it all starts
		 * from. */
		days: GrowthDay[];
		/** What the two shares of 100 are, set after their numbers. */
		whole: string;
		nearly: string;
		/** What the bars under them count. */
		work: string;
		/** What is worth saying of them, between the numbers and the graph. */
		children?: Snippet;
	}

	let { days, whole, nearly, work, children }: Props = $props();

	const AXIS = 34;
	const GAP = 8;
	const DRAWN = { phone: 350, wide: 687 };

	let measured = $state(0);
	const width = $derived(measured || (phone.current ? DRAWN.phone : DRAWN.wide));
	const high = $derived(phone.current ? 170 : 230);
	const low = $derived(phone.current ? 62 : 78);
	const letters = $derived(phone.current ? 13 : 15);
	const above = $derived(letters / 2);
	const foot = $derived(low + letters * 1.5);

	const worked = $derived(days.slice(1));
	const slot = $derived((width - AXIS) / worked.length);
	const across = (n: number): number => AXIS + n * slot;

	const share = $derived(shareScale(Math.max(...days.map((day) => day.whole + day.nearly))));
	const up = (value: number): number => high - (value / share) * high;
	const wholeLine = $derived(line(days.map((day) => day.whole)));
	const bothLine = $derived(line(days.map((day) => day.whole + day.nearly)));

	const drawn = $derived(bars(worked));
	const most = $derived(workScale(Math.max(...drawn.bars.map((bar) => bar.done))));
	const room = $derived(slot * drawn.span);
	const thick = $derived(Math.min(room - (room > 5 ? 2 : 0.6), 20));

	const named = $derived.by(() => {
		const middle = worked.length <= 7 ? slot / 2 : 0;
		let free = 0;
		return ticks(worked.map((day) => day.day)).flatMap(({ at, name }) => {
			const x = across(at) + middle;
			const long = letters * 0.6 * name.length;
			if (x < free || x + long > width + GAP) return [];
			free = x + long + 14;
			return [{ x, name }];
		});
	});

	const now = $derived(days.at(-1));

	function line(values: number[]): string {
		return values.map((value, n) => `${across(n).toFixed(1)} ${up(value).toFixed(1)}`).join(' L');
	}

	function area(top: string): string {
		return `M${AXIS} ${high} L${top} L${width} ${high} Z`;
	}

	/** The last week may have only begun, and then has the room of its days alone. */
	function bar(
		done: number,
		missed: number,
		n: number
	): { x: number; wide: number; right: number; all: number } {
		const from = AXIS + n * room;
		const own = Math.min(room, width - from);
		const wide = Math.min(thick, own);
		return {
			x: from + (own - wide) / 2,
			wide,
			right: ((done - missed) / most) * low,
			all: (done / most) * low
		};
	}
</script>

{#if now !== undefined}
	<figure>
		<ul class="keys">
			<li><i></i><b>{Math.round(now.whole)}</b><span>{whole}</span></li>
			<li><i class="nearly"></i><b>{Math.round(now.nearly)}</b><span>{nearly}</span></li>
		</ul>
		{@render children?.()}
		<div class="graphs" bind:clientWidth={measured}>
			<svg
				viewBox="0 {-above} {width} {high + above + 2}"
				role="img"
				aria-label="Day by day, of 100: {whole}, and {nearly}"
			>
				{#each [0, share / 2, share] as value (value)}
					<line class="grid" x1={AXIS} x2={width} y1={up(value)} y2={up(value)} />
					<text class="amount" x={AXIS - GAP} y={up(value) + letters / 3} font-size={letters}
						>{value}</text
					>
				{/each}
				<path class="nearly" d={area(bothLine)} />
				<path d={area(wholeLine)} />
				<path class="between" d="M{wholeLine}" />
				<line class="ground" x1={AXIS} x2={width} y1={high} y2={high} />
			</svg>
			<div class="work">
				<span class="name">{work}{drawn.span > 1 ? ', by week' : ''}</span>
				<span class="key"><i></i>right first time</span>
				<span class="key"><i class="missed"></i>missed</span>
			</div>
			<svg viewBox="0 {-above} {width} {foot + above + 5}" role="img" aria-label="{work}, day by day">
				<text class="amount" x={AXIS - GAP} y={letters * 0.7} font-size={letters}>{most}</text>
				<line class="grid" x1={AXIS} x2={width} y1="0" y2="0" />
				{#each drawn.bars as { done, missed }, n (n)}
					{#if done > 0}
						{@const { x, wide, right, all } = bar(done, missed, n)}
						<rect {x} y={low - right} width={wide} height={right} />
						{#if missed > 0}
							<rect class="missed" {x} y={low - all} width={wide} height={Math.max(all - right - 1, 1)} />
						{/if}
					{/if}
				{/each}
				<line class="ground" x1={AXIS} x2={width} y1={low} y2={low} />
				{#each named as { x, name } (x)}
					<line class="tick" x1={x} x2={x} y1={low} y2={low + 5} />
					<text {x} y={foot} font-size={letters}>{name}</text>
				{/each}
			</svg>
		</div>
	</figure>
{/if}

<style>
	figure,
	.graphs {
		display: flex;
		flex-direction: column;
		gap: var(--space-3);
		width: 100%;
		margin: 0;
	}

	.keys {
		display: flex;
		flex-direction: column;
		gap: var(--space-2);
		margin: 0;
		padding: 0;
		list-style: none;
	}

	li {
		display: flex;
		align-items: baseline;
		gap: var(--space-3);
	}

	b {
		flex: none;
		width: 1.3em;
		font-size: var(--type-figure);
		line-height: 1.1;
		text-align: right;
	}

	i {
		flex: none;
		align-self: center;
		width: 1.1rem;
		height: 1.1rem;
		background: var(--ink);
	}

	i.nearly {
		background: var(--ink-boundary);
	}

	i.missed {
		background: var(--spot);
	}

	svg {
		display: block;
		width: 100%;
		height: auto;
		overflow: visible;
		fill: var(--ink);
		font-family: var(--serif);
	}

	path.nearly {
		fill: var(--ink-boundary);
	}

	rect.missed {
		fill: var(--spot);
	}

	.between {
		fill: none;
		stroke: var(--paper);
		stroke-width: 2;
	}

	.grid {
		stroke: var(--ink-faint);
		stroke-width: 1;
	}

	.ground {
		stroke: var(--ink);
		stroke-width: 1.5;
	}

	.tick {
		stroke: var(--ink);
		stroke-width: 1;
	}

	.amount {
		text-anchor: end;
	}

	.work {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 0 var(--space-4);
	}

	.name {
		font-size: var(--type-label);
		font-variant-caps: all-small-caps;
		letter-spacing: var(--tracking-label);
	}

	.key {
		display: flex;
		align-items: baseline;
		gap: 0.4em;
		font-size: var(--type-small);
		white-space: nowrap;
	}

	.key i {
		width: 0.75rem;
		height: 0.75rem;
	}

	@media (max-width: 640px) {
		.name {
			width: 100%;
		}

		li {
			gap: var(--space-2);
		}
	}
</style>
