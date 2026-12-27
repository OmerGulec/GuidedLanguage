/** The shape of what the server is to answer; its schema takes the place of these types. */

import type { Example, Grammar, Word } from '../../api/client';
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
	status: Standing;
	/** Null for a background idea, which no one form writes. */
	written: string | null;
	name: string;
}

export type ItemRow = WordRow | GrammarRow;

export type Counts = Record<Standing | 'all', number>;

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

/** Words of one standing among the course's words from one place to another. */
export interface Band {
	from: number;
	to: number;
	rows: WordRow[];
}

export type OftenMissed = ItemRow & { asked: number; missed: number };

type Back = { when: 'waiting' } | { when: 'in days'; days: number } | { when: 'to come' };

interface Item {
	asked: number;
	missed: number;
	/** The day of the last answer. */
	last: string | null;
	back: Back;
	examples: Example[];
}

export interface WordItem extends Item {
	kind: 'word';
	row: WordRow;
	item: Word;
}

export interface GrammarItem extends Item {
	kind: 'grammar';
	row: GrammarRow;
	item: Grammar;
	/** Whether its page has come up in Lessons or New. */
	lesson: 'read' | 'to come';
	/** What it builds on, what builds on it, and the other uses of its form. */
	after: GrammarRow[];
	before: GrammarRow[];
	same: GrammarRow[];
}
