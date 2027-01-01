/** Latin letters turned into kana as they are typed. */

import { toHiragana, toKana } from 'wanakana';

// An n at the end, ん or the start of な or にゃ: the letter after it says which.
const WAITING = /n+y?$/;

/** What stands in a field that is typed in. */
export function asTyped(text: string): string {
	const letters = text.toLowerCase();
	const waiting = WAITING.exec(letters)?.[0] ?? '';
	return converted(letters.slice(0, letters.length - waiting.length)) + waiting;
}

/** The same once nothing more comes: hon is ほん, and so is honn. */
export function finished(text: string): string {
	return converted(text.toLowerCase().trim().replace(/n+$/, 'n'));
}

/** A word's readings without those that only write another in the other kana: ひと, not ヒト too. */
export function distinct(readings: string[]): string[] {
	const sounds = readings.map((reading) => toHiragana(reading));
	return readings.filter((_, n) => sounds.indexOf(sounds[n] ?? '') === n);
}

/** minna is みんな, though a Japanese keyboard takes its nn for ん alone; and typed as such a
 * keyboard wants it, minnna, it is too. */
function converted(letters: string): string {
	const spelled = letters
		.replace(/n{3,}(?=[aiueoy])/g, 'nn')
		.replace(/n{2,}(?![naiueoy])/g, 'n')
		.replace(/tch/g, 'cch');
	return toKana(spelled);
}
