import { MARK_NAMES, type Standing } from '../../ui/Mark.svelte';
import type { Counts, GrammarItem, ItemRow, WordItem } from './answers';

/** What a list holds: everything, all that was met, or one standing. */
export type Show = 'all' | 'learned' | Standing;

export const TITLES: Record<'learned' | Standing, string> = { learned: 'Learned', ...MARK_NAMES };

/** What becomes of the words in a list, where its title does not say. */
export const NOTES: Record<Show, string | null> = {
	all: null,
	learned: null,
	held: null,
	fading:
		'You may have forgotten these. The top ones in each group are the likeliest. Reviews will bring them all back.',
	missed: 'Reviews ask these again.',
	'to come': 'You get these in Today, under New, in this order.'
};

const SAID: Record<Standing, string> = {
	held: 'You know this.',
	fading: 'You may have forgotten this.',
	missed: 'You missed this last time.',
	'to come': 'Not met yet.'
};

/** How many of an item's answers are kept, and so counted. */
export const LAST_ANSWERS = 10;

export const learned = (counts: Counts): number => counts.held + counts.fading + counts.missed;

export function listHref(kind: 'words' | 'grammar', show: Show): string {
	return `/dictionary/${kind}${show === 'all' ? '' : `?show=${show.replace(' ', '-')}`}`;
}

export const itemHref = (id: string): string => `/dictionary/${encodeURIComponent(id)}`;

export function entry(row: ItemRow, note?: string) {
	return {
		id: row.id,
		href: itemHref(row.id),
		standing: row.status,
		written: row.written,
		reading: row.kind === 'word' ? row.reading : null,
		means: row.kind === 'word' ? row.means : row.name,
		note
	};
}

function dated(day: string): string {
	return new Date(`${day}T12:00`).toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});
}

function next(found: WordItem | GrammarItem): string | null {
	switch (found.next.when) {
		case 'new':
			return found.kind === 'word'
				? 'You get it in Today, under New, the most common words first.'
				: 'You get its lesson in Today, under New. You can read it here before that.';
		case 'lesson':
			return 'You get its lesson in Today, under Lessons, before you are asked about it.';
		case 'question':
			return 'You have seen its page. Its question comes next.';
		case 'again':
			return 'Its page comes up again in Reviews.';
		case 'reviews':
			return 'It is waiting in your reviews.';
		case 'days':
			return found.next.days === 1 ? 'Back tomorrow.' : `Back in about ${found.next.days} days.`;
		case 'never':
			return null;
	}
}

/** How its answers went, of as many as are kept. */
function answered(missed: number, asked: number): string {
	if (asked === 1) return missed === 1 ? 'Missed the one time.' : 'Right the one time.';
	const kept = asked === LAST_ANSWERS;
	if (missed > 0) return kept ? `Missed ${missed} of the last ${asked} times.` : `Missed ${missed} of ${asked} times.`;
	return kept ? `Right all of the last ${asked} times.` : `Right all ${asked} times.`;
}

/** How an item stands with the learner, in a few plain sentences; none for what is never asked. */
export function standing(found: WordItem | GrammarItem): string | null {
	const { asked, missed, last, row } = found;
	if (row.status === null) return null;
	const said = [found.next.when === 'question' ? null : SAID[row.status]];
	if (last !== null) said.push(`${answered(missed, asked)} Last asked ${dated(last)}.`);
	said.push(next(found));
	return said.filter((sentence) => sentence !== null).join(' ');
}
