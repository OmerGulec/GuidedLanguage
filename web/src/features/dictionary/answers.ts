/** The shape of what the server is to answer; its schema takes the place of these types. */

import type { Example, Grammar, Unmet, Word } from '../../api/client';
import type { Standing } from '../../ui/Mark.svelte';

export interface WordRow {
	kind: 'word';
	id: string;
	status: Standing;
	written: string;
	/** Null for a word in kana. */
	reading: string | null;
	means: string;
}

export interface GrammarRow {
	kind: 'grammar';
	id: string;
	/** Null for a background idea, which is never asked and in no count. */
	status: Standing | null;
	/** Null for a background idea, which no one form writes. */
	written: string | null;
	name: string;
}

export type ItemRow = WordRow | GrammarRow;

/** Words to come are those not met among the course's 5,000. */
export type Counts = Record<Standing, number>;

export interface Overview {
	words: Counts;
	grammar: Counts;
	/** How many items have been missed often enough to list. */
	often: number;
}

export interface CourseSection {
	title: string;
	rows: GrammarRow[];
}

/** Words of a list that stand from one place to another among the most common. */
export interface Band {
	from: number;
	/** Null for the words past the course's last. */
	to: number | null;
	rows: WordRow[];
}

/** With how many of its last ten answers were misses. */
export type OftenMissed = ItemRow & { missed: number };

/** What comes of an item next: the item in New, its lesson in Lessons, its first question, the
 * page again, its question in Reviews now or in some days, or nothing. */
type Next =
	| { when: 'new' | 'lesson' | 'question' | 'again' | 'reviews' | 'never' }
	| { when: 'days'; days: number };

interface Item {
	/** Of its last answers, up to `LAST_ANSWERS`, to the questions this app asks, elsewhere or here. */
	asked: number;
	missed: number;
	/** The day of the last of them. */
	last: string | null;
	next: Next;
	examples: Example[];
}

export interface WordItem extends Item {
	kind: 'word';
	row: WordRow;
	item: Word;
	/** What a word not met offers, as in the reader; null once met. */
	unmet: Unmet | null;
}

export interface GrammarItem extends Item {
	kind: 'grammar';
	row: GrammarRow;
	item: Grammar;
	/** What it builds on and what builds on it. */
	after: GrammarRow[];
	before: GrammarRow[];
	/** The other uses of its form that were met, and how many are to come (006). */
	same: GrammarRow[];
	same_to_come: number;
}
