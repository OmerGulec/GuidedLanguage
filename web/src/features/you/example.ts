/** A line set as the Library would set it, to show what the learner's settings look like. */

import type { Settings } from '../../api/client';
import type { Tap } from '../../ui/Passage.svelte';

export const EXAMPLE = '新しい靴を買いました。';
export const EXAMPLE_ENGLISH = 'I bought new shoes.';
export const EXAMPLE_NOTE = 'Here the first word is new to you and the second is not known yet.';

export const EXAMPLE_WORDS: Tap[] = [
	{ start: 0, end: 3, role: 'describing', status: 'new' },
	{ start: 3, end: 4, role: 'thing', status: 'unknown' },
	{ start: 4, end: 5, role: 'grammar', status: 'known' },
	{ start: 5, end: 7, role: 'action', status: 'known' },
	{ start: 7, end: 10, role: 'grammar', status: 'known' }
];

const READINGS = [
	{ start: 0, end: 1, kana: 'あたら', known: true },
	{ start: 3, end: 4, kana: 'くつ', known: false },
	{ start: 5, end: 6, kana: 'か', known: true }
];

/** The readings the setting prints over the example. */
export function exampleRuby(readings: Settings['readings']): { start: number; end: number; kana: string }[] {
	if (readings === 'off') return [];
	return READINGS.filter((reading) => readings === 'kanji' || !reading.known);
}
