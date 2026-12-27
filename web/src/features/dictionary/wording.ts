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
	fading: 'You may have forgotten these, the top ones most likely. Reviews will bring them all back.',
	missed: 'Reviews ask these again.',
	'to come': 'New brings these in this order.'
};

const SAID: Record<Standing, string> = {
	held: 'You know this.',
	fading: 'You may have forgotten this.',
	missed: 'You missed this last time.',
	'to come': 'Not met yet.'
};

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
				? 'New brings it in its turn, the most common words first.'
				: 'New brings its lesson in its turn. You can read it here before that.';
		case 'lesson':
			return 'Its lesson comes up in Lessons, before you are asked about it.';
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

/** How an item stands with the learner, in a few plain sentences; none for what is never asked. */
export function standing(found: WordItem | GrammarItem): string | null {
	const { asked, missed, last, row } = found;
	if (row.status === null) return null;
	const said = [found.next.when === 'question' ? null : SAID[row.status]];
	if (last !== null) said.push(`Missed ${missed} of ${asked} times. Last asked ${dated(last)}.`);
	said.push(next(found));
	return said.filter((sentence) => sentence !== null).join(' ');
}
