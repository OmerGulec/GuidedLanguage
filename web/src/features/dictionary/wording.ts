import type { Standing } from '../../ui/Mark.svelte';
import type { Counts, GrammarItem, ItemRow, WordItem } from './answers';

export const STANDINGS: Standing[] = ['known', 'fading', 'missed', 'to come'];

export const NAMES: Record<Standing | 'all', string> = {
	known: 'Known',
	fading: 'Fading',
	missed: 'Missed last time',
	'to come': 'To come',
	all: 'All'
};

/** What a list of one standing is, and what becomes of what is in it. */
export const NOTES: Record<Standing, string> = {
	known: 'You would remember these today.',
	fading: 'You are starting to forget these. Reviews bring them back, the most common first.',
	missed: 'Reviews ask these again, the most common first.',
	'to come': 'New brings these, the most common first.'
};

const SAID: Record<Standing, string> = {
	known: 'You know this.',
	fading: 'You are starting to forget this.',
	missed: 'You missed this last time.',
	'to come': 'Not met yet.'
};

const TO_COME = {
	word: 'New brings it in its turn, the most common words first.',
	grammar: 'New brings its lesson in its turn. You can read it here before that.'
};

export const met = (counts: Counts): number => counts.known + counts.fading + counts.missed;

export function listHref(kind: 'words' | 'grammar', show: Standing | 'all'): string {
	return `/dictionary/${kind}${show === 'all' ? '' : `?show=${show.replace(' ', '-')}`}`;
}

export const itemHref = (id: string): string => `/dictionary/${encodeURIComponent(id)}`;

export function entry(row: ItemRow, marked = true, note?: string) {
	return {
		id: row.id,
		href: itemHref(row.id),
		standing: marked ? row.status : undefined,
		written: row.written,
		reading: row.kind === 'word' ? row.reading : null,
		means: row.kind === 'word' ? row.means : row.name,
		note
	};
}

const times = (n: number): string => (n === 1 ? 'once' : n === 2 ? 'twice' : `${n} times`);

function dated(day: string): string {
	return new Date(`${day}T12:00`).toLocaleDateString('en-GB', {
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});
}

/** How an item stands with the learner, in a few plain sentences. */
export function standing(found: WordItem | GrammarItem): string {
	const { asked, missed, last, back, row } = found;
	const said = [SAID[row.status]];
	if (asked > 0 && last !== null) {
		said.push(`Asked ${times(asked)}, missed ${times(missed)}, last on ${dated(last)}.`);
	}
	if (found.kind === 'grammar' && found.lesson === 'to come' && row.status !== 'to come') {
		said.push('Its lesson has not come up yet. Lessons will bring it.');
	} else if (back.when === 'waiting') said.push('It is waiting in your reviews.');
	else if (back.when === 'in days') said.push(`Back in about ${back.days} days.`);
	else said.push(TO_COME[found.kind]);
	return said.join(' ');
}
