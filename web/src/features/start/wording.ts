/** What the way in says of a pasted list (docs/start.md). */

import type { ListRead } from '../../api/client';

/** Hiragana and katakana, in words most beginners have met. */
export const CAN_YOU_READ = 'ねこ　ありがとう　テレビ';

export const PASSWORDS_DIFFER = 'The two passwords are not the same.';
export const EMAIL_TAKEN = 'That email has an account here already.';

export const ASKED = {
	first:
		'Do you know some Japanese words already? Paste or type them here, one on each line. The app will teach you the others.',
	later:
		"Paste or type the words you know already, one on each line. The app checks them, and doesn't bring them as new."
};
export const TAKES =
	'In kanji, in kana or as it sounds: 猫, ねこ or neko. The reading and the English may stand beside it. You can copy a list from Anki, Renshuu or a spreadsheet.';
export const NO_LIST =
	'No list? Press Skip. When a word you know comes up, press I knew this. You can still paste a list later, under You.';

export const EMPTY = {
	first: 'There is nothing in the box yet. Paste or type some words, or press Skip.',
	later: 'There is nothing in the box yet. Paste or type some words.'
};
export const NO_JAPANESE =
	'There is no Japanese in this list. Copy the Japanese words too, or write them as they sound: neko for ねこ.';

export const DOUBTFUL = 'The most common one is ticked. Tick every one you know.';
export const LEFT_OUT = "Names, whole sentences and words the dictionary doesn't have. They are left out.";
export const YOURS = 'Yours already';

/** Marks are checked within three weeks, unless they are more than the reviews of that time hold
 * (014). */
const CHECKED_WITHIN = 21;
const MONTH = 30;
/** Past this many lines left out, the rest is only counted. */
const MOST_NAMED = 100;

export function found(words: number): string {
	if (words === 0) return 'No new words';
	return `${words.toLocaleString('en')} ${words === 1 ? 'word' : 'words'} found`;
}

/** What happens to the words ticked. `example` is one of them that is asked in kanji though the
 * learner has it in kana, where there is one. */
export function checked(
	words: number,
	reviewsADay: number,
	example: { typed: string; written: string } | null
): string {
	const known =
		words === 1
			? 'It will count as known. The app checks it'
			: 'They will count as known. The app checks each one';
	const missed = 'What you miss, it teaches you.';
	const days = Math.ceil(words / Math.max(1, reviewsADay));
	if (days > CHECKED_WITHIN) {
		const months = Math.max(1, Math.round(days / MONTH));
		const long = months === 1 ? 'a month' : `${months} months`;
		return `${known}, at most ${reviewsADay} a day, so that takes about ${long}. ${missed}`;
	}
	const so =
		example === null
			? ''
			: `, written as Japanese texts mostly write it: ${example.typed} comes as ${example.written}`;
	return `${known} in the next three weeks${so}. ${missed}`;
}

/** Of the words of a list that the learner has met here or brought along before. */
export function already(words: number, besides: boolean): string {
	const more = besides ? ' more' : '';
	return words === 1
		? `One${more} is yours already, so nothing changes for it.`
		: `${words.toLocaleString('en')}${more} are yours already, so nothing changes for them.`;
}

export function leftOver(lines: number): string {
	const rest = lines === 1 ? 'The last line is' : `The last ${lines.toLocaleString('en')} lines are`;
	return `${rest} left over: the list is longer than what is read at once. Paste the rest as a list of its own afterwards.`;
}

export function named(lines: string[]): string {
	const more = lines.length - MOST_NAMED;
	const shown = lines.slice(0, MOST_NAMED).join('、');
	return more > 0 ? `${shown} and ${more.toLocaleString('en')} more` : shown;
}

/** One of the words ticked that is typed in kana and comes in kanji. */
export function inKanji(
	list: ListRead,
	ticked: ReadonlySet<string>
): { typed: string; written: string } | null {
	for (const { typed, words } of list.lines) {
		const row = words.map((word) => word.row).find(({ id }) => ticked.has(id));
		if (row?.reading === typed) return { typed, written: row.written };
	}
	return null;
}
