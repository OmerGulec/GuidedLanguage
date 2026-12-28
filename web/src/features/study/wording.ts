/** What each step says to the learner: the question a card asks, and when to pass it. */

import type { Judged, Part, Step } from '../../api/client';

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
	typed: 'Which word goes in the gap? Type it.',
	spelling: 'You know this word in another spelling. How is it read here?',
	spellingAndMeaning:
		'You know this word in another spelling. How is it read here, and what does it mean?',
	marked: 'What does the marked part do here?',
	sentence: 'What does this sentence say?'
};

/** What each list of choices offers. */
export const PICKS: Record<Asks, string> = { reading: 'Read', meaning: 'Means', word: 'The word' };

export const YOUR_ANSWER = 'The word';
export const TYPE_AS_IT_SOUNDS = 'As it sounds: yoi turns into よい.';

/** What is said of another word, which is not said to fit or not unless its page says why. */
export function tryAgain(typed: string, judged: Extract<Judged, { kind: 'another' }>): string {
	const after = judged.starts === null ? '' : `: ${judged.starts}…`;
	const said = judged.why === null ? `I'm after another one${after}` : `Not that one. ${judged.why}`;
	return `You typed ${typed}. ${said}${/[.…!?]$/.test(said) ? '' : '.'}`;
}

/** The form the sentence takes, where another form of the word was typed. */
export function hereItIs(form: string): string {
	return `Here it is ${form}.`;
}

export function readIn(days: number): string {
	return `You'll read it in about ${days} days.`;
}

export function typedAgain(days: number): string {
	return `This isn't a fail. You'll read it in about ${days} days, and type it again in about two months.`;
}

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
		case 'spelling':
			return card.picks.length > 1 ? QUESTIONS.spellingAndMeaning : QUESTIONS.spelling;
		case 'gap':
			return QUESTIONS.gap;
		case 'cloze':
			return QUESTIONS.typed;
		case 'sentence':
			return card.marked ? QUESTIONS.marked : QUESTIONS.sentence;
	}
}

/** When to pass a card the learner marks themselves. */
export function passWhen(card: Card): string {
	switch (card.rung) {
		case 'recognize':
		case 'gap':
		case 'cloze':
			return 'Pass if you had both the reading and the main meaning.';
		case 'spelling':
			return 'Pass if you had the reading.';
		case 'sentence':
			return 'Pass if you knew what the marked part does.';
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
	reteach: 'You missed this one, so here is its page before it is asked again.',
	lesson:
		'You came here with some grammar. Its lessons, and those of what it builds on, come once each, before their reviews.'
};
