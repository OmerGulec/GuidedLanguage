/** What each step says to the learner: the question a card asks, and when to pass it. */

import type { Part, Step } from '../../api/client';

type Card = Extract<Step, { kind: 'card' }>;
type Page = Extract<Step, { kind: 'page' }>;

export const TITLES: Record<Part, string> = { reviews: 'Reviews', new: 'New' };

export const DONE: Record<Part, string> = {
	reviews: 'All reviews are done for today.',
	new: "Today's new items are done."
};

export const QUESTIONS = {
	word: 'What does this word mean, and how is it read?',
	marked: 'What does the marked part do here?',
	sentence: 'What does this sentence say?'
};

export function question(card: Card): string {
	switch (card.rung) {
		case 'recognize':
			return QUESTIONS.word;
		case 'sentence':
			return card.marked ? QUESTIONS.marked : QUESTIONS.sentence;
	}
}

export function passWhen(card: Card): string {
	switch (card.rung) {
		case 'recognize':
			return 'Pass if you had both the reading and the main meaning.';
		case 'sentence':
			return card.marked
				? 'Pass if you knew what the marked part does.'
				: 'Pass if you understood the whole sentence.';
	}
}

export function pageLabel(page: Page): string {
	const kind = page.item.kind === 'word' ? 'word' : 'grammar';
	switch (page.reason) {
		case 'new':
			return `New ${kind}`;
		case 'reteach':
			return kind === 'word' ? 'Word again' : 'Grammar again';
	}
}

export const RETEACH_NOTE = 'You missed this one several times, so here it is again.';
