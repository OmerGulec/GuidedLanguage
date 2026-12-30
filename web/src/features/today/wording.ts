/** What Today says of the day's work, and of the cards behind its numbers. */

import type { DayCard, DayList, DayPart, DayShow, Miss, Today } from '../../api/client';
import { itemHref } from '../../ui/address';
import type { Count } from '../../ui/Count.svelte';
import { MARK_NAMES } from '../../ui/Mark.svelte';
import type { Step } from '../../ui/Steps.svelte';

/** A list of Today, and whether of its words or its grammar alone. */
export interface Open {
	show: DayShow;
	of: 'words' | 'grammar' | null;
}

export const TITLES: Record<DayShow, string> = {
	lessons: 'Lessons',
	reviews: 'Reviews',
	new: 'New today',
	missed: 'Missed today',
	held: MARK_NAMES.held,
	back: 'Back today',
	learned: 'Known since today',
	fading: MARK_NAMES.fading,
	added: 'Words you added'
};

/** What a list holds, where its title does not say. */
export function note(show: DayShow, of: Open['of']): string | null {
	switch (show) {
		case 'back':
			return 'You had begun to forget these. Today you knew them again.';
		case 'learned':
			return 'You met these today, and know them now.';
		case 'fading': {
			const said = 'You may have forgotten these, the first ones most likely.';
			return of === 'words' ? `${said} Reviews will bring them all back.` : said;
		}
		case 'added':
			return 'Those to come are first among your new words, in this order.';
		default:
			return null;
	}
}

/** Of grammar the learner knew before the app had taught it (014). */
export const CAME_ALONG =
	'Some of this grammar came with you, so its lessons come first: in Today, under Lessons, three a day.';

const PARTS: Record<DayPart, string> = {
	coming: 'To come',
	again: 'Missed today, asked again',
	missed: MARK_NAMES.missed,
	fading: MARK_NAMES.fading,
	held: MARK_NAMES.held,
	done: 'Done',
	lessons: 'In Lessons',
	reviews: 'In Reviews',
	new: 'In New',
	all: 'All'
};

export function partTitle(part: DayPart, show: DayShow): string {
	if (part !== 'done') return PARTS[part];
	const said: Partial<Record<DayShow, string>> = { new: 'Met', lessons: 'Read', added: 'Learned' };
	return said[show] ?? PARTS.done;
}

/** Why some cards of a list say the word alone. */
export function covered(show: DayShow): string {
	switch (show) {
		case 'reviews':
			return 'Each opens, with its reading and meaning, once you have answered it.';
		case 'new':
			return 'A word alone is one you know, in another spelling. It opens once you have answered it.';
		default:
			return 'A word alone may still be asked today. It opens once it was, or once your reviews are done.';
	}
}

export function unnamed(amount: number, besides: boolean): string {
	const more = besides ? ' more' : '';
	return amount === 1
		? `One${more} asks you for the word itself, so it is not named here.`
		: `${amount}${more} ask you for the word itself, so they are not named here.`;
}

/** Of the questions on words the list shows already. */
export function respelled(amount: number): string {
	return amount === 1
		? 'One more asks you one of these words in another spelling.'
		: `${amount} more ask you these words in another spelling.`;
}

export function counted(amount: number, noun: string): string {
	return `${amount.toLocaleString('en')} ${noun}${amount === 1 ? '' : 's'}`;
}

export function dated(day: string): string {
	return new Date(`${day}T12:00`).toLocaleDateString('en-GB', {
		weekday: 'long',
		day: 'numeric',
		month: 'long'
	});
}

const SHOWS = Object.keys(TITLES) as DayShow[];

/** The list the address asks for; null for the day alone. */
export function asked(address: Pick<URLSearchParams, 'get'>): Open | null {
	const show = SHOWS.find((known) => known === address.get('list'));
	const of = address.get('of');
	if (show === undefined) return null;
	return { show, of: of === 'words' || of === 'grammar' ? of : null };
}

export function listHref(show: DayShow, of: Open['of'] = null): string {
	return `/?list=${show}${of === null ? '' : `&of=${of}`}`;
}

/** How many a list holds, those it does not show too. */
export function size(list: DayList): number {
	return list.groups.reduce((sum, group) => sum + group.cards.length, list.unnamed + list.respelled);
}

/** What stands beside a list's title: how much is in it. */
export function amount(list: DayList, of: Open['of'], day: Today | null): string | undefined {
	const all = size(list);
	const done = list.groups.find((group) => group.name === 'done')?.cards.length ?? 0;
	switch (list.show) {
		case 'lessons':
			return all > done ? `${all - done} to come` : `${done} read`;
		case 'reviews':
			return all > done ? `${all - done} to come` : `${done} done`;
		case 'new':
			return counted(all, 'item');
		case 'added':
			return counted(all, 'word');
		case 'missed':
			return day === null ? undefined : `${all} of ${day.answered}`;
		default:
			return counted(all, of === 'words' ? 'word' : of === 'grammar' ? 'grammar point' : 'item');
	}
}

const NONE_TODAY = 'None today';
const RETAUGHT_INSTEAD = 'What you missed is taught again today, in place of anything new.';

function step(
	name: string,
	href: string,
	left: number,
	noun: string,
	done: { amount: number; unit: string },
	list?: DayShow
): Step {
	const opened = list === undefined ? undefined : listHref(list);
	if (left > 0) {
		const unit = left === 1 ? noun : `${noun}s`;
		return { name, href, count: { amount: left, href: opened }, unit };
	}
	if (done.amount === 0) return { name, href: null, count: null, unit: NONE_TODAY };
	return { name, href: null, count: { amount: done.amount, href: opened }, unit: done.unit };
}

/** How many of a step's cards were missed, once any was. */
function missed(amount: number, left: number): Step['note'] {
	if (amount === 0) return undefined;
	return [{ amount, href: listHref('missed') }, left > 0 ? ' missed so far.' : ' of them missed.'];
}

/** The day's steps. `starts` is the first line of the next reading, once it is known. */
export function stepsOf(day: Today, starts: string | null): Step[] {
	const lessons = step(
		'Lessons',
		'/lessons',
		day.lessons,
		'lesson',
		{ amount: day.lessons_read, unit: 'read' },
		'lessons'
	);
	const reviews = step(
		'Reviews',
		'/reviews',
		day.reviews,
		'card',
		{ amount: day.reviewed, unit: 'done' },
		'reviews'
	);
	const met = { amount: day.met, unit: 'met' };
	// An amount and not a number of things, so it opens nothing.
	const reading = step('Reading', '/library', day.reading, 'word', {
		amount: day.words_read,
		unit: day.words_read === 1 ? 'word read' : 'words read'
	});
	return [
		// Only a learner who came with grammar has lessons ahead of the reviews.
		...(day.lessons + day.lessons_read > 0
			? [{ ...lessons, note: missed(day.missed.lessons, day.lessons) }]
			: []),
		{ ...reviews, note: missed(day.missed.reviews, day.reviews) },
		{
			...step('New', '/new', day.new, 'item', met, 'new'),
			note: day.retaught_instead ? [RETAUGHT_INSTEAD] : missed(day.missed.new, day.new)
		},
		{ ...reading, note: starts === null ? undefined : [`It starts: ${starts}`] }
	];
}

/** What tomorrow brings, if nothing more is done today; null where that is nothing. */
export function tomorrow(day: NonNullable<Today['tomorrow']>): string | null {
	const brings = [
		...(day.lessons > 0 ? [counted(day.lessons, 'lesson')] : []),
		...(day.reviews > 0 ? [counted(day.reviews, 'review')] : []),
		...(day.new > 0 ? [`${day.new} new`] : [])
	];
	const last = brings.pop();
	if (last === undefined) return null;
	return `Tomorrow: ${brings.length === 0 ? last : `${brings.join(', ')} and ${last}`}.`;
}

/** What is said of the words the learner added, their numbers opening the list of them. */
export function addedSoFar({ added, waiting }: Today): (string | Count)[] {
	if (added === 0) return ['Met a word in a game, a song or a book?'];
	const href = listHref('added');
	const said = ['You have added ', { amount: added, href }, added === 1 ? ' word' : ' words'];
	return waiting === 0 ? [...said, '.'] : [...said, ', ', { amount: waiting, href }, ' still to come.'];
}

function why({ how, picked, apart }: Miss): (string | { picked: string })[] {
	switch (how) {
		case 'picked': {
			const said = picked.flatMap((choice, n) => [n === 0 ? 'You picked ' : ' and ', { picked: choice }]);
			return [...said, ['.', ...apart].join(' ')];
		}
		case 'typed':
			return ['You typed ', ...picked.map((typed) => ({ picked: typed })), '.'];
		case 'guessed':
			return ['You said you guessed.'];
		case 'unknown':
			return ["You said you didn't know."];
		case 'in a text':
			return ["You didn't get it in a text."];
	}
}

/** A card as it is drawn: one covered says the word alone, and opens nothing. */
export function drawn(card: DayCard) {
	if (card.kind === 'covered') {
		const { key, written, answers } = card;
		return { key, written, reading: null, accent: null, means: null, answers };
	}
	const { key, written, reading, accent, means, answers, miss, met } = card;
	return {
		key,
		href: itemHref(card.item),
		written,
		reading,
		accent,
		means,
		answers,
		why: miss === null ? undefined : why(miss),
		note: card.grammar ? 'grammar' : card.added && met === null ? 'you added this' : undefined,
		met: met ?? undefined
	};
}
