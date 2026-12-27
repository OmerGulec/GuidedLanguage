/** What each step says to the learner: the question a card asks, and when to pass it. */

import type { Part, Step } from '../../api/client';

type Card = Extract<Step, { kind: 'card' }>;
type Page = Extract<Step, { kind: 'page' }>;
type Asks = Card['picks'][number]['asks'];

export const TITLES: Record<Part, string> = { lessons: 'Lessons', reviews: 'Reviews', new: 'New' };

export const DONE: Record<Part, string> = {
	lessons: "Today's lessons are done.",
	reviews: 'All reviews are done for today.',
	new: "Today's new items are done."
};

export const QUESTIONS = {
	word: 'What does this word mean, and how is it read?',
	readAndMeaning: 'How is this read, and what does it mean?',
	meaning: 'What does this word mean?',
	gap: 'Which word goes in the gap?',
	marked: 'What does the marked part do here?',
	sentence: 'What does this sentence say?'
};

/** What each list of choices offers. */
export const PICKS: Record<Asks, string> = { reading: 'Read', meaning: 'Means', word: 'The word' };

export const FIRST_IN_YOUR_HEAD = 'Answer in your head first.';
export const COMES_BACK = 'It comes back before you finish today.';

export function backIn(days: number): string {
	return days <= 1 ? 'Back tomorrow.' : `Back in about ${days} days.`;
}

export function question(card: Card): string {
	switch (card.rung) {
		case 'recognize':
			if (card.picks.length === 0) return QUESTIONS.word;
			return card.picks.length === 1 ? QUESTIONS.meaning : QUESTIONS.readAndMeaning;
		case 'gap':
			return QUESTIONS.gap;
		case 'sentence':
			return card.marked ? QUESTIONS.marked : QUESTIONS.sentence;
	}
}

/** When to pass a card the learner marks themselves. */
export function passWhen(card: Card): string {
	switch (card.rung) {
		case 'recognize':
		case 'gap':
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
		case 'lesson':
			return 'Grammar lesson';
	}
}

/** Why the page is shown, where its label does not say. */
export const PAGE_NOTES: Record<Page['reason'], string | null> = {
	new: null,
	reteach: 'You missed this one several times, so here it is again.',
	lesson:
		'Grammar you already had when you came here, or what it builds on. Its lesson comes once, before its reviews.'
};
