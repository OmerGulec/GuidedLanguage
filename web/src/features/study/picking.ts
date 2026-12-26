/** Questions answered by picking one of a few choices. */

import type { Step } from '../../api/client';

type Pick = Extract<Step, { kind: 'card' }>['picks'][number];

export interface Asked extends Pick {
	/** The right choice among the wrong ones, in the order shown. */
	choices: string[];
}

/** Each question with its choices in an order of their own, so that none is known by its place. */
export function shuffled(picks: Pick[]): Asked[] {
	return picks.map((pick) => ({
		...pick,
		choices: [pick.right, ...pick.wrong.map((choice) => choice.text)]
			.map((choice) => ({ choice, place: Math.random() }))
			.sort((a, b) => a.place - b.place)
			.map(({ choice }) => choice)
	}));
}

/** Whether every question was answered, and rightly. */
export function allRight(asked: Asked[], picked: string[]): boolean {
	return asked.every((pick, n) => picked[n] === pick.right);
}

export function wronglyPicked(asked: Asked[], picked: string[]): Pick['wrong'] {
	return asked.flatMap((pick, n) => pick.wrong.filter((choice) => choice.text === picked[n]));
}
