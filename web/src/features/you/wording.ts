/** What You says of how far the learner has come. */

import type { PastedBefore, Progress, StudyDay } from '../../api/client';
import { WEEK } from '../../ui/growth';

export const OF_REAL_JAPANESE = 'Of 100 lines of real Japanese';

export type Kind = Progress['kinds'][number]['kind'];

export const KINDS: Record<Kind, string> = {
	chats: 'Chats',
	manga: 'Manga',
	work: 'Talk at work',
	novels: 'Visual novels',
	stories: 'Stories'
};

/** Reviews come when about one in ten will have slipped; far from that, saying so would comfort or
 * reproach. */
const AS_PLANNED = { least: 5, most: 15 };

export function said(remark: NonNullable<Progress['remark']>): string {
	switch (remark.kind) {
		case 'after-break':
			return `After ${remark.days} days away you were down to ${remark.left}, counting both. Now you're at ${remark.now}.`;
		case 'words':
			return `You know ${remark.known} of every 100 words in them.`;
		case 'grammar-missing':
			return `You know every word in ${remark.lines} of them, but not always the grammar yet.`;
	}
}

/** The week up to today, today included. */
export function lastWeek(days: StudyDay[]): string {
	const week = days.slice(1).slice(-WEEK);
	const total = (of: 'reviews' | 'missed' | 'new' | 'words_read'): number =>
		week.reduce((sum, day) => sum + day[of], 0);

	const reviews = total('reviews');
	const work = `${total('new').toLocaleString('en')} new words and grammar points. ${total('words_read').toLocaleString('en')} words read.`;
	if (reviews === 0) return `No reviews. ${work}`;

	const missed = 100 - Math.round((100 * (reviews - total('missed'))) / reviews);
	const answered = `${reviews.toLocaleString('en')} reviews, ${100 - missed} of every 100 right first time.`;
	const planned = missed >= AS_PLANNED.least && missed <= AS_PLANNED.most;
	return `${answered} ${work}${planned ? ' About one in ten missed is as planned.' : ''}`;
}

export function counted(broughtAlong: boolean): string {
	const lines =
		"Lines from the Library, as many of each kind, with readings printed over kanji you don't know yet. Words and grammar both count.";
	const first = broughtAlong
		? ' The first weeks also show what you still knew from Renshuu.'
		: '';
	return `${lines}${first} The app goes by your answers. Whether you understood a line, it can't tell.`;
}

/** Renshuu is the one app that answers can be brought from. */
export function answers(total: number, broughtAlong: number): string {
	const all = `${total.toLocaleString('en')} so far`;
	return broughtAlong === 0
		? `${all}.`
		: `${all}, ${broughtAlong.toLocaleString('en')} of them from Renshuu.`;
}

export const WORDS_YOU_KNOW =
	"Words you know from elsewhere, an app or a textbook, can be pasted as a list, so that New doesn't bring them.";

const words = (count: number): string =>
	`${count.toLocaleString('en')} ${count === 1 ? 'word' : 'words'}`;

export function listed(list: PastedBefore): string {
	const day = new Date(`${list.day}T12:00`).toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});
	const asked = list.words - list.unasked;
	const so = asked === 0 ? 'none asked yet' : `${asked.toLocaleString('en')} asked so far`;
	return `Your list of ${day}: ${words(list.words)}, ${so}.`;
}

/** What taking a list back does. */
export function newAgain(list: PastedBefore): string {
	if (list.unasked === list.words) return 'Its words are new again.';
	const rest = list.unasked === 1 ? 'The one word' : `The ${words(list.unasked)}`;
	return `${rest} no question has asked yet ${list.unasked === 1 ? 'is' : 'are'} new again.`;
}

export function takenBack(count: number): string {
	return `Taken back: ${words(count)} ${count === 1 ? 'is' : 'are'} new again.`;
}

export function copyName(saved: Date): string {
	return `guidedlanguage-${saved.toISOString().slice(0, 10)}.json`;
}

export function copied(last: Date | null): string {
	const what =
		'A file with all of them, to keep somewhere else. One command on the PC puts them back.';
	if (last === null) return `${what} Not saved yet.`;
	const thisYear = last.getFullYear() === new Date().getFullYear();
	const day = last.toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'long',
		...(thisYear ? {} : { year: 'numeric' })
	});
	return `${what} Last saved ${day}.`;
}
