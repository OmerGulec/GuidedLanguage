import { expect, test, type Locator, type Page } from '@playwright/test';

import type { DayList, Progress, Reading, Today, WordItem, WordList } from '../src/api/client';
import { QUESTIONS } from '../src/features/study/wording';
import { loading, openedOn, stepOf, Walk, ZONE } from './walk';

const REVIEWS_WALKED = 8;
// Cards of the list beside the day that a phone shows under it.
const SHOWN_UNDER = 3;
// More reviews than come before the first word to be typed.
const MOST_BEFORE_TYPING = 60;
// More sentences than a first day's reading holds, at three words or more each.
const SENTENCES_TO_READ = 50;
// More presses of Done than a three-month learner's day of reading takes.
const PRESSES_TO_END_DAY = 40;
// Lines shown above and below a stretch for context.
const CONTEXT = 3;
const LONG_WORD = 'コミュニケーション';
const DAY_DONE = "That was the day's reading. Read on as long as you like.";
const LONGEST_NEW = 40;
const DAY = 24 * 60 * 60 * 1000;
// Words chosen with Learn this that a day teaches first (009).
const CHOSEN_A_DAY = 3;
const CHOSEN_IN = 'Where you chose to learn it:';
// Grammar lessons a day (013).
const LESSONS_A_DAY = 3;
// How long a change may take to be saved, so a change never sent fails fast.
const SAVING = 10_000;

// A new learner's first three days: each day's New, met and then checked.
const FIRST_DAYS = ['day-zero', 'second-day', 'third-day'] as const;

for (const learner of FIRST_DAYS) {
	test(`${learner}: every new item met with its examples, then each checked once`, async ({
		browser
	}, info) => {
		const walk = await Walk.start(browser, learner, info.outputPath('video'));
		await walk.shot('1-today');
		if (learner === 'day-zero') expect(await walk.lines()).toContain('None today');
		await walk.open('/new');

		const seen: string[] = [];
		let missed = false;
		let readings = 0;
		for (let n = 0; n < LONGEST_NEW; n++) {
			const screen = await walk.screen();
			await walk.expectPlainWords();
			if (screen === 'done') break;

			if (screen === 'page') {
				// Every page comes before every check.
				expect(seen).not.toContain('card');
				const lines = await walk.lines();
				const kind = lines.includes('New grammar') ? 'grammar' : 'word';
				expect(lines).toContain(`New ${kind}`);
				await expect(walk.phone.locator('main [lang=ja]').first()).toBeVisible();
				if (kind === 'grammar') expect(lines).toContain('In real sentences');
				readings += await walk.phone.locator('main rt').count();
				const count = seen.filter((s) => s === kind).length;
				if (kind === 'grammar' || count === 0) await walk.shot(`2-new-${kind}-${count + 1}`);
				seen.push(kind);
				// Left at its end, a page is followed by the next one's beginning.
				const main = walk.phone.locator('main');
				await main.evaluate((m) => m.scrollTo(0, m.scrollHeight));
				await walk.press('Continue');
				expect(await main.evaluate((m) => m.scrollTop)).toBe(0);
				continue;
			}

			expect(screen).toBe('card');
			if (!seen.includes('card')) await walk.shot('3-check');
			seen.push('card');
			const asksWord = (await walk.lines()).includes(QUESTIONS.typedReading);
			// The first check is missed once, so its retry shows at the end.
			await walk.turn(missed);
			if (asksWord) await walk.expectNoReadingOverTheWord();
			if (seen.filter((s) => s === 'card').length === 1) await walk.shot('4-check-answer');
			await walk.mark(missed);
			missed = true;
		}

		// A beginner reads kana only, so the kanji they meet carry readings.
		expect(readings).toBeGreaterThan(0);
		expect(await walk.screen()).toBe('done');
		await walk.shot('5-new-done');
		await walk.press('Continue');
		await walk.shot('6-today-after');
		await walk.end();
	});
}

test('lessons: grammar brought along is taught, then asked, before its reviews', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'importer', info.outputPath('video'));
	const phone = walk.phone;
	const step = (name: string) => stepOf(phone, name);
	const heading = () => phone.locator('main [lang=ja]').first().innerText();
	await walk.shot('1-today');
	await expect(step('Lessons')).toContainText(`${LESSONS_A_DAY} lessons`);
	const reviews = await step('Reviews').innerText();
	await walk.press('Continue');

	// One already known is skipped, and the next takes its place among the day's three.
	const skipped = await heading();
	await walk.press('I knew this');
	expect(await heading()).not.toBe(skipped);

	for (let n = 0; n < LESSONS_A_DAY; n++) {
		expect(await walk.screen()).toBe('page');
		expect(await walk.lines()).toContain('Grammar lesson');
		await walk.expectPlainWords();
		if (n === 0) await walk.shot('2-lesson');
		await walk.press('Continue');
	}

	for (let n = 0; (await walk.screen()) === 'card'; n++) {
		expect(await walk.lines()).toContain(QUESTIONS.marked);
		if (n === 0) await walk.shot('3-question');
		await walk.turn(true);
		if (n === 0) await walk.shot('4-answer');
		await walk.mark(true);
	}
	expect(await walk.screen()).toBe('done');
	await walk.press('Continue');
	await expect(step('Lessons')).toContainText(`${LESSONS_A_DAY} read`);
	await walk.shot('5-today-after');

	// New opens with every review left.
	expect(await step('Reviews').innerText()).toBe(reviews);
	await loading(phone, () => step('New').getByRole('link', { name: 'New' }).click());
	expect(await walk.lines()).toContain('New word');
	await walk.shot('6-new-before-reviews');
	await walk.end();
});

test('the dictionary: a lesson from its list and back to the same place, and a search', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'importer', info.outputPath('video'));
	const phone = walk.phone;
	const main = phone.locator('main');
	const scrolled = () => main.evaluate((m) => m.scrollTop);

	await walk.open('/dictionary');
	await walk.shot('7-dictionary');
	await loading(phone, () => phone.getByRole('link', { name: 'Grammar' }).click());
	await walk.expectPlainWords();
	await walk.shot('8-grammar');

	// Back leads to the same place in the list, with the part that was opened still open.
	const verbs = phone.getByRole('button', { name: 'Verbs' });
	await verbs.click();
	const lesson = main.locator('li a').filter({ hasText: 'action in progress' });
	await lesson.scrollIntoViewIfNeeded();
	const left = await scrolled();
	expect(left).toBeGreaterThan(0);
	await loading(phone, () => lesson.click());
	expect(await scrolled()).toBe(0);
	await walk.expectPlainWords();
	await walk.shot('9-lesson');
	await walk.press('Back');
	await expect(verbs).toHaveAttribute('aria-expanded', 'true');
	await expect.poll(scrolled).toBe(left);

	await walk.press('Back');
	await loading(phone, () => phone.getByRole('searchbox').fill('手伝ってもらった'));
	await expect(main).toContainText('is made of:');
	await expect(main.getByRole('listitem')).toHaveCount(3);
	await loading(phone, () => main.getByRole('link', { name: '手伝う' }).click());
	await walk.shot('10-word');
	await walk.press('Back');
	await expect(phone.getByRole('searchbox')).toHaveValue('手伝ってもらった');

	// A long word is set smaller, on one line and inside the screen.
	await loading(phone, () => phone.getByRole('searchbox').fill(LONG_WORD));
	await loading(phone, () => main.getByRole('link', { name: LONG_WORD }).first().click());
	const set = await main.getByText(LONG_WORD, { exact: true }).first().evaluate((word) => ({
		lines: word.getBoundingClientRect().height / parseFloat(getComputedStyle(word).lineHeight),
		over: word.scrollWidth - word.clientWidth
	}));
	expect(set.lines).toBeCloseTo(1);
	expect(set.over).toBeLessThanOrEqual(0);

	// A button says what it does before it is pressed, and what came of it in its place.
	await walk.open('/dictionary/words?show=held');
	await loading(phone, () => main.locator('li a').first().click());
	const forgot = main.getByRole('button', { name: 'I forgot this' });
	await expect(forgot).toContainText("comes back in today's reviews");
	await walk.shot('11-known-word');
	await forgot.click();
	await expect(main).toContainText('Noted.');
	await expect(main).toContainText(/in (your )?reviews\./i);
	await expect(forgot).toHaveCount(0);
	await walk.end();
});

test('the dictionary: closing a part of a list moves nothing else on the screen', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'importer', info.outputPath('video'));
	await walk.openBoth('/dictionary/words');

	for (const page of [walk.phone, walk.desktop]) {
		const places = async (heading: Locator) => {
			const around = await page.locator('nav a, h1').all();
			return Promise.all([...around, heading].map((one) => one.boundingBox()));
		};
		const length = (): Promise<number> =>
			page.evaluate(() =>
				Math.max(
					document.documentElement.scrollHeight,
					document.querySelector('main')?.scrollHeight ?? 0
				)
			);
		const first = page.getByRole('button', { name: 'The 500 most common' });
		const second = page.getByRole('button', { name: '501 to 1,000' });
		const longest = await length();

		// At the top the page gets too short to scroll, and its scrollbar goes.
		let before = await places(first);
		await first.click();
		await expect(first).toHaveAttribute('aria-expanded', 'false');
		expect(await places(first)).toEqual(before);
		expect(await length()).toBeLessThan(longest);
		await first.click();

		// Further down it gets shorter than where it is scrolled to.
		await second.click();
		await expect(second).toHaveAttribute('aria-expanded', 'true');
		await second.evaluate((heading) => heading.scrollIntoView());
		before = await places(second);
		await second.click();
		await expect(second).toHaveAttribute('aria-expanded', 'false');
		expect(await places(second)).toEqual(before);

		// The room kept for that is gone once it is no longer needed.
		await page.evaluate(() => {
			scrollTo(0, 0);
			document.querySelector('main')?.scrollTo(0, 0);
		});
		await expect.poll(length).toBe(longest);
	}
	await walk.end();
});

// Before the reviews, which the same learner answers.
test('today: each number opens its list, covered until answered, and Back finds its place', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const { phone, desktop } = walk;
	const api = async <T>(path: string): Promise<T> =>
		(await (await phone.request.get(new URL(path, walk.base).href)).json()) as T;
	const cards = (page: Page) => page.locator('main ul > li');
	// The day is still there behind a list, so going back to it asks the server for nothing.
	const backToTheDay = async (): Promise<void> => {
		await phone.getByRole('button', { name: 'Back' }).click();
		await expect(phone.getByRole('heading', { name: 'Today', exact: true })).toBeVisible();
	};
	const day = await api<Today>('/api/today');
	await walk.shot('today-1');

	// A phone shows the first few of the list a laptop has beside the day.
	await expect(cards(phone)).toHaveCount(SHOWN_UNDER);
	await expect(cards(desktop)).toHaveCount(day.new);
	await expect(stepOf(phone, 'Reading').getByRole('link')).toHaveCount(1);

	// What is still to come in the reviews says the word alone, and opens nothing.
	await loading(phone, () => stepOf(phone, 'Reviews').getByRole('link', { name: 'cards' }).click());
	const coming = await api<DayList>('/api/today/list?show=reviews');
	const named = coming.groups.flatMap((group) => group.cards);
	await expect(phone.getByText(`${day.reviews} to come`)).toBeVisible();
	await expect(cards(phone)).toHaveCount(named.length);
	await expect(cards(phone).getByRole('link')).toHaveCount(0);
	await walk.expectPlainWords();
	await walk.shot('today-2-reviews');
	await walk.open('/');

	// Once missed, it is in a list of its own, which says why, and its card opens its page.
	await loading(phone, () => stepOf(phone, 'Reviews').getByRole('link', { name: 'Reviews' }).click());
	await walk.turn(false);
	await walk.mark(false);
	await walk.open('/');
	const reviewed = stepOf(phone, 'Reviews');
	await expect(reviewed).toContainText('1 missed so far.');
	await expect(phone.getByRole('row', { name: 'back today' })).toBeVisible();
	await loading(phone, () => reviewed.getByRole('link', { name: '1', exact: true }).click());
	await expect(phone.getByText('1 of 1')).toBeVisible();
	await expect(cards(phone)).toHaveCount(1);
	await walk.shot('today-3-missed');
	await loading(phone, () => cards(phone).getByRole('link').click());
	await walk.press('Back');
	await expect(phone.getByRole('heading', { name: 'Missed today' })).toBeVisible();
	await backToTheDay();

	// Back finds a long list where it was left, and the day where the number was pressed.
	const scrolled = () => phone.locator('main').evaluate((main) => main.scrollTop);
	const known = phone.getByRole('row', { name: 'Known' }).getByRole('link').first();
	await loading(phone, () => known.click());
	await cards(phone).last().scrollIntoViewIfNeeded();
	const left = await scrolled();
	expect(left).toBeGreaterThan(0);
	await loading(phone, () => cards(phone).last().getByRole('link').click());
	await walk.press('Back');
	await expect.poll(scrolled).toBe(left);
	await walk.end();
});

test('reviews: practice only, each card asking its question in words', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	await walk.shot('1-today');
	await walk.press('Continue');
	// What was missed too often has its page again first.
	while ((await walk.screen()) === 'page') await walk.press('Continue');

	const missed = async (): Promise<number> => {
		const today = await walk.phone.request.get(new URL('/api/today', walk.base).href);
		return ((await today.json()) as Today).missed.reviews;
	};
	let slipped = false;
	for (let n = 0; n < REVIEWS_WALKED; n++) {
		expect(await walk.screen()).toBe('card');
		// The first card after two that the app marks is missed.
		const slips: boolean = !slipped && n > 1 && walk.marks();
		slipped ||= slips;
		await walk.expectPlainWords();
		const lines = await walk.lines();
		expect(lines).not.toContain('New word');
		expect(lines).not.toContain('New grammar');
		expect(Object.values(QUESTIONS).some((asked) => lines.includes(asked))).toBe(true);
		if (n === 0) await walk.shot('2-card');
		// Once a grammar card has graduated, only its answer marks the form.
		const unmarked = lines.includes(QUESTIONS.sentence);
		if (unmarked) await expect(walk.phone.locator('main mark')).toHaveCount(0);
		const sentence = walk.phone.locator('main p[lang=ja]').first();
		const asksSentence = unmarked || lines.includes(QUESTIONS.marked);
		const place = asksSentence ? await sentence.boundingBox() : null;
		const before = await missed();
		await walk.turn(!slips);
		// The answer comes under the sentence, which stays where it was read.
		if (place !== null) expect((await sentence.boundingBox())?.y).toBeCloseTo(place.y, 0);
		if (unmarked) await expect(walk.phone.locator('main mark')).not.toHaveCount(0);
		if (lines.includes(QUESTIONS.typedReading)) await walk.expectNoReadingOverTheWord();
		if (n === 0) await walk.shot('3-card-answer');
		if (n === 6 && !slips) {
			// Beside an answer, Undo takes back that answer, not the card before it.
			await walk.phone.getByRole('button', { name: 'Undo' }).click();
			expect(await walk.lines()).toEqual(lines);
			await walk.turn(true);
		}
		if (slips) {
			// The miss is kept before the learner goes on, or leaves, and Undo takes it back.
			await expect.poll(missed, { timeout: SAVING }).toBe(before + 1);
			await walk.phone.getByRole('button', { name: 'Undo' }).click();
			await expect.poll(missed, { timeout: SAVING }).toBe(before);

			// Where the server does not answer once, Continue sends it again, and it is kept once.
			await walk.phone.route('**/api/events', (route) => route.abort(), { times: 1 });
			await walk.turn(false);
			await expect(walk.phone.locator('main')).toContainText('The server did not answer');
			expect(await missed()).toBe(before);
		}
		await walk.mark(!slips);
		if (slips) {
			expect(await missed()).toBe(before + 1);
			await expect(walk.phone.locator('main')).not.toContainText('The server did not answer');
		}
		if (n === 4) {
			await loading(walk.phone, () => walk.phone.getByRole('button', { name: 'Undo' }).click());
		}
	}

	expect(slipped).toBe(true);

	await walk.phone.getByRole('link', { name: 'Today' }).first().click();
	await walk.shot('4-today-after');
	await walk.end();
});

test('adding a word: found in a pasted sentence, told of, met, and its reading typed', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'third-day', info.outputPath('video'));
	const phone = walk.phone;
	const main = phone.locator('main');
	const api = async <T>(path: string): Promise<T> =>
		(await (await phone.request.get(new URL(path, walk.base).href)).json()) as T;

	// Words to come that nothing was written for, one for each half of the scene.
	const coming = await api<WordList>('/api/dictionary/words?show=coming');
	const rows = coming.parts.flatMap((part) => part.rows).filter((row) => row.reading !== null);
	const unwritten: WordItem[] = [];
	for (const row of rows.reverse()) {
		const item = await api<WordItem>(`/api/dictionary/items/${encodeURIComponent(row.id)}`);
		if (item.item.page === null && item.item.spellings.includes(row.written)) unwritten.push(item);
		if (unwritten.length === 2) break;
	}
	const [found, added] = unwritten;
	if (found === undefined || added === undefined) throw new Error('every word has a page');

	await walk.open('/');
	await expect(main).toContainText('Met a word in a game');
	await loading(phone, () => main.getByRole('link', { name: 'Add a word' }).click());
	// Longer than is looked up, a paste is left whole and told so.
	const long = '古い。'.repeat(70);
	await phone.getByRole('searchbox').fill(long);
	await expect(main).toContainText('That is 210 letters, and 200 is the most.');
	await expect(phone.getByRole('searchbox')).toHaveValue(long);
	const sentence = `古い、${found.row.written}！`;
	await loading(phone, () => phone.getByRole('searchbox').fill(sentence));
	await expect(main).toContainText('Words in this sentence:');
	await walk.expectPlainWords();
	await phone.screenshot({ path: 'screenshots/third-day/adding-1-sentence-phone.png' });
	await loading(phone, () => main.getByRole('link', { name: found.row.written }).click());
	await loading(phone, () => main.getByRole('button', { name: 'Learn this' }).click());
	await expect(main).toContainText('It comes tomorrow, first among your new words.');
	await expect(main.locator('mark').first()).toHaveText(found.row.written);

	const told = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	const source = main.getByLabel('Where it is from, if you like');
	await source.fill("The game I'm playing");
	await loading(phone, () => source.blur());
	expect((await told).postData()).toContain(sentence);
	await walk.expectPlainWords();
	await phone.screenshot({ path: 'screenshots/third-day/adding-2-chosen-phone.png', fullPage: true });

	await walk.open('/');
	await loading(phone, () => main.getByText('You have added').getByRole('link').first().click());
	await expect(phone.getByRole('heading', { name: 'Words you added' })).toBeVisible();
	await expect(main).toContainText("The game I'm playing");
	await phone.screenshot({ path: 'screenshots/third-day/adding-3-list-phone.png' });
	await loading(phone, () => main.locator('ul a').first().click());
	await loading(phone, () => main.getByRole('button', { name: "Don't learn this" }).click());
	await expect(main.getByRole('button', { name: 'Learn this', exact: false })).toBeVisible();

	// Time does not pass in the walkthrough, so the other was added yesterday.
	const chosen = {
		kind: 'chosen',
		item: added.row.id,
		passage: null,
		spelling: added.row.written,
		sentence: `${added.row.written}だ。`,
		meaning: null,
		source: 'A song'
	};
	const yesterday = new Date(Date.now() - DAY).toISOString();
	await phone.request.post(new URL('/api/events', walk.base).href, {
		data: [{ id: 'added-yesterday', at: yesterday, payload: chosen }]
	});
	await walk.open('/new');
	await expect(main).toContainText('Where you met it:');
	await expect(main.getByRole('button', { name: "Don't learn this" })).toBeVisible();
	await walk.shot('adding-4-met');
	while ((await walk.screen()) === 'page') await walk.press('Continue');

	// Letters left over are no reading, and get one more try.
	expect(await walk.lines()).toContain(QUESTIONS.typedReading);
	await walk.type('xq');
	await expect(phone.getByRole('status')).toContainText('That is no reading. Try once more.');
	await phone.screenshot({ path: 'screenshots/third-day/adding-5-once-more-phone.png' });
	await walk.type(added.item.readings[0] ?? '');
	await expect(phone.getByRole('status')).toContainText('Read right.');
	await expect(main).toContainText('A song');
	await phone.screenshot({ path: 'screenshots/third-day/adding-6-read-phone.png' });
	await walk.press('Pass');
	await walk.end();
});

test('typing: a word typed into its sentence, with one more try after another word', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'back-after-months', info.outputPath('video'));
	const phone = walk.phone;
	await walk.press('Continue');
	for (let n = 0; walk.wanted() === undefined; n++) {
		expect(n).toBeLessThan(MOST_BEFORE_TYPING);
		await walk.turn(true);
		await walk.mark(true);
	}
	await walk.expectPlainWords();
	expect(await walk.lines()).toContain(QUESTIONS.typed);
	await walk.shot('1-question');

	// Latin letters are kana as they are typed, and the field takes the next try at once.
	const field = phone.locator('main input');
	await field.pressSequentially('neko');
	await expect(field).toHaveValue('ねこ');
	await field.press('Enter');
	await expect(phone.getByRole('status')).toContainText('You typed ねこ.');
	await expect(field).toHaveValue('');
	await expect(field).toBeFocused();
	await phone.screenshot({ path: 'screenshots/back-after-months/2-another-word-phone.png' });

	await walk.type(walk.wanted() ?? '');
	await expect(phone.getByRole('status')).toContainText("Right. You'll read it in about 3 days.");
	await phone.screenshot({ path: 'screenshots/back-after-months/3-right-phone.png' });
	await walk.press('Continue');
	await walk.end();
});

test('library: a real text read, an item looked up, the next text', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	const answered = phone.waitForResponse((r) => r.url().endsWith('/api/reader/next'));
	await walk.openBoth('/library');
	const { offer } = (await (await answered).json()) as Reading;
	if (offer?.kind !== 'text') throw new Error('the three-month learner is offered no text');

	// The stretch in ink, with up to three lines before and after it fading out for context; the
	// page opens on it, not on the context above.
	const { first, last } = offer.stretch;
	const around = Math.min(first, CONTEXT) + Math.min(offer.text.lines.length - 1 - last, CONTEXT);
	const lines = phone.locator('main .script .line');
	const stretch = phone.locator('main .script > .row:not(.faded)');
	await expect(stretch).toHaveCount(last - first + 1);
	await expect(phone.locator('main .script > .row.faded')).toHaveCount(around);
	expect(await openedOn(phone.locator('main .script > .row.first'))).toBe(true);
	await expect(phone.getByRole('link', { name: /^From / })).toHaveAttribute('href', /^https:/);
	// The source line: when it was written, where its source says, then how polite, how long and
	// under what licence.
	await expect(phone.getByText(/ lines · /)).toHaveText(
		/^([A-Z][a-z]+ \d{4} · )?(casual|polite|casual and polite) · \d+ lines · CC BY/i
	);
	await walk.expectPlainWords(true);

	// Each word in the ink of what it does, what is not yet learned drawn under it.
	const tap = (kind: string) => phone.locator(`main [role=button].${kind}`).first();
	const inks = await Promise.all(
		['thing', 'action', 'describing', 'grammar'].map((role) =>
			tap(role).evaluate((span) => getComputedStyle(span).color)
		)
	);
	expect(new Set(inks).size).toBe(inks.length);
	await expect(tap('unknown')).toHaveCSS('text-decoration-line', 'underline');
	await walk.snap('library-1-text');

	// Word boundaries: a fine rule under every word, red in its place where a word is not known,
	// kept for the learner's next visit.
	await walk.both((page) => page.getByRole('button', { name: 'Show word boundaries' }).click());
	await expect(tap('known')).toHaveCSS('text-decoration-line', 'underline');
	const rules = await Promise.all(
		['known', 'unknown'].map((status) =>
			tap(status).evaluate((span) => getComputedStyle(span).textDecorationColor)
		)
	);
	expect(new Set(rules).size).toBe(2);
	await walk.openBoth('/library');
	await expect(phone.getByRole('button', { name: 'Hide word boundaries' })).toBeVisible();
	await walk.snap('library-1-boundaries');

	// A tap shows what was tapped, is recorded as a lookup, and offers the line's English.
	const lookup = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.both(async (page) => {
		const unknown = page.locator('main [role=button].unknown');
		const any = page.locator('main [role=button]');
		await ((await unknown.count()) > 0 ? unknown : any).first().click();
	});
	expect((await lookup).postData()).toContain('looked-up');
	await walk.both((page) => page.getByRole('button', { name: 'Translate the line' }).click());
	await expect(phone.locator('.sheet p.italic')).toBeVisible();
	await walk.expectPlainWords(true);
	await walk.snap('library-2-looked-up');

	// A word not met yet offers Learn this, where the app can teach it, and I know this.
	const unknowns = phone.locator('main [role=button].unknown');
	const offering = async (name: string, besides = ''): Promise<number> => {
		for (let n = 0; n < (await unknowns.count()); n++) {
			if ((await unknowns.nth(n).innerText()) === besides) continue;
			await unknowns.nth(n).click();
			if ((await phone.getByRole('button', { name }).count()) > 0) return n;
		}
		throw new Error(`no word in the text offers ${name}`);
	};
	const choosing = await offering('Learn this');
	const chosenWord = await unknowns.nth(choosing).innerText();
	await walk.desktop.locator('main [role=button].unknown').nth(choosing).click();
	const chosen = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.both((page) => page.getByRole('button', { name: 'Learn this' }).click());
	expect((await chosen).postData()).toContain('"chosen"');
	await expect(phone.getByText('You chose to learn this.', { exact: false })).toBeVisible();
	await walk.snap('library-2-learn-this');

	const knowing = await offering('I know this', chosenWord);
	const word = unknowns.nth(knowing);
	const spelled = await word.innerText();
	await walk.desktop.locator('main [role=button].unknown').nth(knowing).click();
	await walk.both((page) => page.getByRole('button', { name: 'I know this' }).click());
	await expect(phone.getByText('Marked as known.', { exact: false })).toBeVisible();
	await expect(phone.getByText('Not known yet.')).toHaveCount(0);
	await expect(phone.locator('main [role=button].unknown', { hasText: spelled })).toHaveCount(0);
	await walk.snap('library-2-i-know-this');

	// A name is tapped as any word is, and says it is one, read as the text reads it. Not every
	// text has one.
	if ((await phone.locator('main [role=button].name').count()) > 0) {
		await walk.both((page) => page.locator('main [role=button].name').first().click());
		await expect(phone.getByText('Names count as known', { exact: false })).toBeVisible();
		await walk.snap('library-2-name');
	}

	// The day's reading ends with whichever text its words run out in, said once.
	let ended = false;
	const press = async (name: string): Promise<void> => {
		await walk.pressBoth(name);
		ended ||= (await walk.lines()).includes(DAY_DONE);
	};

	// Done records the stretch as read in its text, and not the context around it.
	const read = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await press('Done');
	const recorded = (await read).postDataJSON() as { payload: { kind: string; text?: string } }[];
	expect(recorded).toHaveLength(last - first + 1);
	expect(recorded.every((event) => event.payload.kind === 'read' && event.payload.text)).toBe(true);

	// The next text opens on its own stretch, and Skip this chat skips it for good.
	expect(await openedOn(phone.locator('main .script > .row.first'))).toBe(true);
	const next = await lines.first().innerText();
	await walk.snap('library-3-next-text');
	const skipped = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.pressBoth('Skip this chat');
	expect((await skipped).postData()).toContain('skipped');
	await expect(lines.first()).not.toHaveText(next);

	// This reads wrong hides a text for good too, and says what becomes of it.
	const wrong = await lines.first().innerText();
	const flagged = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.pressBoth('This reads wrong');
	expect((await flagged).postData()).toContain('reads-wrong');
	await expect(lines.first()).not.toHaveText(wrong);
	await expect(
		phone.getByText('That text will not be shown to you again.', { exact: false })
	).toBeInViewport();
	await walk.snap('library-4-reads-wrong');

	for (let n = 0; n < PRESSES_TO_END_DAY && !ended; n++) await press('Done');
	expect(ended).toBe(true);
	await expect(phone.locator('header span')).toHaveCount(0);
	await walk.end();
});

test('library: the keyboard cursor moves word by word, and Enter looks one up', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const page = walk.desktop;
	await walk.openBoth('/library');
	// The stretch's rows, in ink, not the context around them.
	const lines = page.locator('main .script > .row:not(.faded)');
	const events = (): Promise<string> =>
		page.waitForRequest((r) => r.url().endsWith('/api/events')).then((r) => r.postData() ?? '');

	// Where a keyboard is in use, the entry's empty place says how to reach a word without the
	// mouse; a phone shows nothing there.
	const hint = 'to see what it is';
	await expect(page.getByText(hint, { exact: false })).toBeVisible();
	await expect(walk.phone.getByText(hint, { exact: false })).toHaveCount(0);

	// → starts on the first word read, past the context above it, and goes on into the next line;
	// ← comes back.
	await page.keyboard.press('ArrowRight');
	await expect(lines.first().locator('[role=button]').first()).toBeFocused();
	const firstLine = await lines.first().locator('[role=button]').count();
	for (let n = 0; n < firstLine; n++) await page.keyboard.press('ArrowRight');
	await expect(lines.nth(1).locator('[role=button]').first()).toBeFocused();
	await page.keyboard.press('ArrowLeft');
	await expect(lines.first().locator('[role=button]').last()).toBeFocused();
	await walk.snap('library-keyboard-1-cursor');

	// Enter looks up the word the cursor is on, and nothing else.
	const lookedUp = events();
	await page.keyboard.press('Enter');
	expect(await lookedUp).toContain('looked-up');
	await expect(lines.first().locator('[role=button]').last()).toHaveAttribute('aria-pressed', 'true');
	await expect(page.getByRole('button', { name: 'Close' })).toBeVisible();
	await walk.snap('library-keyboard-2-looked-up');

	// However little of the text is left beside it, the entry starts on the screen.
	await lines.last().locator('[role=button]').last().click();
	await expect
		.poll(() => page.locator('main aside').evaluate((entry) => entry.getBoundingClientRect().top))
		.toBeGreaterThanOrEqual(0);

	// Esc closes the entry and leaves the words, so Enter is the page's key again.
	await page.keyboard.press('Escape');
	await expect(page.getByRole('button', { name: 'Close' })).toHaveCount(0);
	await expect(page.locator('main [role=button]:focus')).toHaveCount(0);
	const read = events();
	await page.keyboard.press('Enter');
	expect(await read).toContain('"read"');
	await walk.end();
});

test('learn this: words chosen in yesterday\'s reading are met first, with their lines', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	const api = (path: string): string => new URL(path, walk.base).href;

	// Time does not pass in the walkthrough, so the words are chosen as yesterday's reading did.
	const reading = (await (await phone.request.get(api('/api/reader/next'))).json()) as Reading;
	expect(reading.offer?.kind).toBe('text');
	const lines = reading.offer?.kind === 'text' ? reading.offer.text.lines : [];
	const learnable = Object.keys(reading.unmet).filter((item) => reading.unmet[item] === 'learnable');
	const yesterday = new Date(Date.now() - DAY).toISOString();
	const choices = learnable.slice(0, CHOSEN_A_DAY).map((item, n) => ({
		id: `chosen-yesterday-${n}`,
		at: yesterday,
		payload: {
			kind: 'chosen',
			item,
			passage: lines.find((line) => line.spans.some((span) => span.items.includes(item)))?.passage
		}
	}));
	expect(choices).toHaveLength(CHOSEN_A_DAY);
	const sent = await phone.request.post(api('/api/events'), { data: choices });
	expect((await sent.json()).refused).toEqual([]);

	await walk.open('/new');
	let shown = false;
	for (let n = 0; n < CHOSEN_A_DAY; n++) {
		expect(await walk.lines()).toContain('New word');
		if (!shown && (await walk.lines()).includes(CHOSEN_IN)) {
			await walk.expectPlainWords();
			await walk.shot('learn-this-met');
			shown = true;
		}
		await walk.press('Continue');
	}
	expect(shown).toBe(true);
	await walk.end();
});

test("library: sentences on their own before texts open, the day's reading counted down", async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'second-day', info.outputPath('video'));
	const phone = walk.phone;
	await walk.open('/library');

	await expect(phone.locator('main p[lang=ja]')).toBeVisible();
	await expect(phone.locator('main .script')).toHaveCount(0);
	await walk.expectPlainWords(true);
	await expect(phone.getByRole('link', { name: /^From / })).toHaveAttribute('href', /^https:/);
	await walk.shot('library-1-sentence');

	const tap = async (page: Page): Promise<void> => {
		const unknown = page.locator('main [role=button].unknown');
		const any = page.locator('main [role=button]');
		await ((await unknown.count()) > 0 ? unknown : any).first().click();
	};
	await tap(phone);
	await expect(phone.getByRole('button', { name: 'Translate the line' })).toHaveCount(0);
	await walk.shot('library-2-looked-up', tap);
	const miss = phone.getByRole('button', { name: "I didn't get this" });
	if ((await miss.count()) > 0) {
		await miss.click();
		await expect(phone.getByText('Noted.')).toBeVisible();
	}

	await phone.getByRole('button', { name: 'Show translation' }).click();
	await walk.shot('library-3-translation', async (page) => {
		await page.getByRole('button', { name: 'Show translation' }).click();
	});

	// The day's reading counts down in words to its end, and the Library reads on.
	const left = phone.locator('header span');
	const words = async (): Promise<number> =>
		(await left.count()) === 0 ? 0 : Number((await left.innerText()).split(' ')[0]);
	let now = await words();
	expect(now).toBeGreaterThan(0);
	for (let read = 0; now > 0 && read < SENTENCES_TO_READ; read++) {
		await expect(left).toHaveText(new RegExp(`^${now} words? left today$`));
		await walk.press('Done');
		await expect.poll(words).toBeLessThan(now);
		now = await words();
	}
	await expect(left).toHaveCount(0);
	expect(await walk.lines()).toContain("That was the day's reading. Read on as long as you like.");
	await walk.shot('library-4-reading-done');

	const today = await phone.request.get(new URL('/api/today', phone.url()).href);
	expect((await today.json()).reading).toBe(0);
	await walk.end();
});

test('you: how much of real text is known, day by day, and a copy of the answers', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	const main = phone.locator('main');
	const far = main.locator('figure');

	await walk.openBoth('/you');
	const fetched = async <T>(path: string): Promise<T> =>
		(await (await phone.request.get(new URL(path, walk.base).href)).json()) as T;
	const { days } = await fetched<Progress>('/api/progress');
	const today = days.at(-1);
	if (today === undefined) throw new Error('no days to show');
	await expect(far.getByRole('listitem')).toHaveText([
		`${Math.round(today.known)}where you know everything`,
		`${Math.round(today.one_missing)}more where one thing is missing`
	]);
	// A bar for each day with reviews, and what was missed on top of it.
	await expect(far.locator('rect:not(.missed)')).toHaveCount(
		days.slice(1).filter((day) => day.reviews > 0).length
	);
	await expect(far.locator('rect.missed')).toHaveCount(
		days.slice(1).filter((day) => day.missed > 0).length
	);
	await walk.expectPlainWords();
	await walk.shot('you-0-how-far');

	await expect(main).toContainText('Not saved yet.');
	const saving = phone.waitForEvent('download');
	await phone.getByRole('button', { name: 'Save a copy' }).click();
	const saved = await saving;
	expect(saved.suggestedFilename()).toMatch(/^guidedlanguage-\d{4}-\d\d-\d\d\.json$/);
	expect(await saved.failure()).toBeNull();
	const copy = await fetched<{ events: unknown[] }>('/api/answers/copy');
	expect(copy.events.length).toBeGreaterThan(days.reduce((sum, day) => sum + day.reviews, 0));
	await expect(main).toContainText('Last saved');

	await phone.getByRole('link', { name: 'Settings' }).click();
	await expect(phone.getByRole('heading', { name: 'How Japanese is shown' })).toBeInViewport();
	await walk.end();
});

test('you: how Japanese is shown, the day\'s amounts, then signing out', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	const words = phone.locator('main .word');
	const rubies = phone.locator('main rt');
	const colours = async (status: string): Promise<Set<string>> =>
		new Set(
			await phone
				.locator(`main .word${status}`)
				.evaluateAll((spans) => spans.map((span) => getComputedStyle(span).color))
		);
	const saving = async (action: () => Promise<void>): Promise<void> => {
		const saved = phone.waitForResponse(
			(r) => r.url().endsWith('/api/settings') && r.request().method() === 'PUT',
			{ timeout: SAVING }
		);
		await action();
		await saved;
	};
	const choose = (group: string, option: string): Promise<void> =>
		saving(() => phone.getByRole('group', { name: group }).getByLabel(option).check());

	// The Library as a learner first finds it: each word in the ink of what it does.
	await walk.open('/library');
	await expect(words.first()).toBeVisible();
	const inked = (await colours('.known')).size;
	expect(inked).toBeGreaterThan(1);
	const readOverUnknown = await rubies.count();

	await walk.open('/you');
	await walk.expectPlainWords();
	await walk.shot('you-1-settings');

	// Coloured by what the learner knows: every known word in ink, unknown ones red, whatever
	// they do; and still underlined.
	await choose('Colour', 'What you know');
	await walk.shot('you-2-by-knowledge');
	await walk.open('/library');
	expect((await colours('.known')).size).toBe(1);
	const unknown = await colours('.unknown');
	expect(unknown.size).toBe(1);
	expect([...unknown][0]).not.toBe([...(await colours('.known'))][0]);
	await expect(phone.locator('main .word.unknown').first()).toHaveCSS(
		'text-decoration-line',
		'underline'
	);
	await walk.shot('you-3-library-by-knowledge');

	// No colour at all, and readings over every word in kanji: more readings than over the
	// words not known yet; then none.
	await walk.open('/you');
	await choose('Colour', 'None');
	await choose('Readings over kanji', 'Over every word in kanji');
	await walk.open('/library');
	expect((await colours('')).size).toBe(1);
	expect(await rubies.count()).toBeGreaterThan(readOverUnknown);
	await walk.shot('you-4-library-plain');
	await walk.open('/you');
	await choose('Readings over kanji', 'None');
	await walk.open('/library');
	await expect(words.first()).toBeVisible();
	await expect(phone.locator('main .word:not(.name) rt')).toHaveCount(0);

	// The day's amounts reach Today at once, and the device's time zone is a press away.
	await walk.open('/you');
	const budget = phone.getByLabel('New words and grammar a day');
	await budget.fill('3');
	await saving(() => budget.blur());
	await saving(() => phone.getByRole('button', { name: `Use this device's, ${ZONE}` }).click());
	await expect(phone.getByText(ZONE, { exact: true })).toBeVisible();
	await walk.open('/');
	await expect(stepOf(phone, 'New')).toContainText('3 items');
	await walk.shot('you-5-today');

	// Signing out ends the session for good.
	await walk.open('/you');
	await phone.getByRole('button', { name: 'Sign out' }).click();
	await phone.waitForURL(/\/sign-in$/);
	const today = await phone.request.get(new URL('/api/today', phone.url()).href);
	expect(today.status()).toBe(401);
	await walk.end();
});
