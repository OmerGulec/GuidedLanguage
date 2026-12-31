import type { Added, Counts, Found, Item, ItemRow, Show, Standing } from '../../api/client';
import { itemHref } from '../../ui/address';
import { MARK_NAMES } from '../../ui/Mark.svelte';

export const TITLES: Record<'learned' | Standing, string> = { learned: 'Learned', ...MARK_NAMES };

/** What becomes of the words in a list, where its title does not say. */
export const NOTES: Record<Show, string | null> = {
	all: null,
	learned: null,
	held: null,
	fading:
		'You may have forgotten these. The top ones in each group are the likeliest. Reviews will bring them all back.',
	missed: 'Reviews ask these again.',
	coming: 'You get these in Today, under New: words you chose, then those with a page of their own, the most common first.'
};

/** Of grammar the learner knew before the app had taught it, by an import or a tick (014). */
export const CAME_ALONG =
	'Some of this grammar came with you, so you have not had its lessons yet. They come in Today, under Lessons, three a day.';

export function cameAlong(amount: number): string {
	return amount === 1
		? 'One of these grammar points came with you. Its lesson is still to come.'
		: `${amount} of these grammar points came with you. Their lessons are still to come.`;
}

/** So many of a thing: 1 word, 1,415 words. */
export function counted(amount: number, thing: string): string {
	return `${amount.toLocaleString('en')} ${thing}${amount === 1 ? '' : 's'}`;
}

const SAID: Record<Standing, string> = {
	held: 'You know this.',
	fading: 'You may have forgotten this.',
	missed: 'You missed this last time.',
	coming: 'Not met yet.'
};

/** How many of an item's answers the server keeps, and so counts. */
export const LAST_ANSWERS = 10;

export const learned = (counts: Counts): number => counts.held + counts.fading + counts.missed;

const SHOWS: Show[] = ['all', 'learned', 'held', 'fading', 'missed', 'coming'];

/** What the address of a list asks for. */
export function asked(show: string | null): Show {
	return SHOWS.find((known) => known === show) ?? 'all';
}

export function listHref(kind: 'words' | 'grammar', show: Show): string {
	return `/dictionary/${kind}${show === 'all' ? '' : `?show=${show}`}`;
}

export function entry(row: ItemRow, note?: string) {
	return {
		id: row.id,
		href: itemHref(row.id),
		standing: row.standing,
		written: row.written,
		reading: row.kind === 'word' ? row.reading : null,
		means: row.kind === 'word' ? row.means : row.name,
		note
	};
}

// As much as the server looks up.
const LONGEST_TYPED = 200;

/** Said of a paste too long to look up; null for any other. */
export function tooLong(typed: string): string | null {
	const { length } = typed.trim();
	if (length <= LONGEST_TYPED) return null;
	return `That is ${length.toLocaleString('en')} letters, and ${LONGEST_TYPED} is the most. Leave only the sentence with your word in it.`;
}

/** A word found in a sentence, which its page then knows. */
export function inSentence({ row, spelling }: Found['sentence'][number], sentence: string) {
	return { ...entry(row), href: itemHref(row.id, { sentence, spelling }) };
}

/** When a word the learner chose comes. */
export function comes(when: NonNullable<Added['comes']>): string {
	switch (when) {
		case 'today':
			return "It is among today's new words.";
		case 'tomorrow':
			return 'It comes tomorrow, first among your new words.';
		case 'later':
			return 'It comes first among your new words, after those you added before it.';
		case 'paused':
			return 'It waits: in You, the words you added are set to none a day.';
	}
}

export const NOT_SURE = 'Not sure';

function dated(day: string): string {
	return new Date(`${day}T12:00`).toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});
}

function next(item: Item): string | null {
	const { kind, row, stands } = item;
	// A word chosen to be learned comes ahead of its turn, which its page says instead.
	if (kind === 'word' && item.unmet === 'chosen') return null;

	switch (stands.next.when) {
		case 'new':
			return kind === 'word'
				? 'You get it in Today, under New: words with a page of their own first, the most common ahead.'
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
			return stands.next.days === 1 ? 'Back tomorrow.' : `Back in about ${stands.next.days} days.`;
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

/** Of learned grammar whose lesson is still to come: that before what its answers say, which were
 * given without one. */
function broughtAlong({ missed, asked, last }: Item['stands']): string {
	const brought = 'It came with you, so you have not had its lesson yet.';
	if (last === null) {
		return `${brought} You get it in Today, under Lessons, before you are asked about it.`;
	}
	return (
		`${brought} You get it in Today, under Lessons, before you are asked again. ` +
		`${answered(missed, asked)} Last asked ${dated(last)}, here or in the app it came from.`
	);
}

/** How an item stands with the learner, in a few plain sentences; none for what is never asked. */
export function standing(item: Item): string | null {
	const { row, stands } = item;
	// Of a word the learner chose, its page says when it comes.
	if (item.kind === 'word' && (item.added?.comes ?? null) !== null) return null;
	if (row.standing === null || (item.kind === 'word' && item.unmet === 'latin')) return null;
	if (stands.next.when === 'lesson' && row.standing !== 'coming') return broughtAlong(stands);
	const said = [stands.next.when === 'question' ? null : SAID[row.standing]];
	if (stands.last !== null) {
		said.push(`${answered(stands.missed, stands.asked)} Last asked ${dated(stands.last)}.`);
	}
	said.push(next(item));
	return said.filter((sentence) => sentence !== null).join(' ');
}
