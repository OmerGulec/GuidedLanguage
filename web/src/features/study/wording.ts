/** What each step says to the learner: the question a card asks, and when to pass it. */

import type { Judged, Part, ReadAs, Step } from '../../api/client';

type Card = Extract<Step, { kind: 'card' }>;
type Page = Extract<Step, { kind: 'page' }>;
type Asks = Card['picks'][number]['asks'];

export const TITLES: Record<Part, string> = { lessons: 'Lessons', reviews: 'Reviews', new: 'New' };

export const DONE: Record<Part, string> = {
	lessons: "Today's lessons are done.",
	reviews: 'All reviews are done for today.',
	new: "Today's new items are done."
};

/** What is left of a part. Lessons and New show a page of each item and then ask it, so they hold more
 * steps than Today counts items. */
export function stillLeft(part: Part, left: number): string {
	if (part === 'reviews') return `${left} left`;
	return left === 1 ? '1 step left' : `${left} steps left`;
}

export const QUESTIONS = {
	readAndMeaning: 'How is this read, and what does it mean?',
	meaning: 'What does this word mean?',
	typedReading:
		'What does it mean, and how is it read? Answer in your head first, then type how it is read.',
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

export const HOW_IT_IS_READ = 'How it is read';
export const READ_RIGHT = 'Read right. Pass if you had the meaning too.';

/** Of a spelling read as it nearly always is, where the card asks for a word hardly ever written
 * so: かれの for 彼の, which is あの in old books. */
export function readAsUsual(spelling: string, usual: string, asked: string): string {
	return `Read right: ${spelling} is mostly ${usual}. Here it stands for ${asked}. Pass if you had that word too.`;
}

/** What is said of a try that gets another; null for one that ends the question. */
export function onceMore(judged: ReadAs): string | null {
	switch (judged) {
		case 'nearly':
			return "Nearly. Before a vowel or y, type ん as n'. Try once more.";
		case 'another':
			return 'Another word written so is read like that. Try once more.';
		case 'unreadable':
			return 'That is no reading. Try once more.';
		case 'right':
		case 'usual':
		case 'wrong':
			return null;
	}
}

/** Over the first question on a word of a list the learner pasted. */
export const FROM_YOUR_LIST = 'From your list';

export const FIRST_IN_YOUR_HEAD = 'Answer in your head first.';
export const COMES_BACK = 'It comes back before you finish today.';

export function backIn(days: number): string {
	return days <= 1 ? 'Back tomorrow.' : `Back in about ${days} days.`;
}

export function question(card: Card): string {
	switch (card.rung) {
		case 'recognize':
			if (card.types === 'reading') return QUESTIONS.typedReading;
			return card.picks.length > 1 ? QUESTIONS.readAndMeaning : QUESTIONS.meaning;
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
			// Only a word in kana is marked without its reading typed.
			return 'Pass if you had the meaning.';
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
