import { expect, test, type Page } from '@playwright/test';

import type { Reading } from '../src/api/client';
import { QUESTIONS } from '../src/features/study/wording';
import { Walk } from './walk';

const REVIEWS_WALKED = 8;
// Texts tried in turn for one that goes on past its stretch.
const TEXTS_TO_READ_ON = 5;
// More sentences than a first day's reading holds, at three words or more each.
const SENTENCES_TO_READ = 50;
// More presses of Read on and Next text than a three-month learner's day of reading takes.
const PRESSES_TO_END_DAY = 40;
const DAY_DONE = "That was the day's reading. Read on as long as you like.";
const LONGEST_NEW = 40;
const DAY = 24 * 60 * 60 * 1000;
// Words chosen with Learn this that a day teaches first (009).
const CHOSEN_A_DAY = 3;
const CHOSEN_IN = 'Where you chose to learn it:';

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
				await walk.press('Continue');
				continue;
			}

			expect(screen).toBe('card');
			if (!seen.includes('card')) await walk.shot('3-check');
			seen.push('card');
			const asksWord = (await walk.lines()).includes(QUESTIONS.word);
			await walk.press('Show');
			if (asksWord) await walk.expectNoReadingOverTheWord();
			if (seen.filter((s) => s === 'card').length === 1) await walk.shot('4-check-answer');
			// The first check is missed once, so its retry shows at the end.
			await walk.press(missed ? 'Pass' : 'Fail');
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

test('reviews: practice only, each card asking its question in words', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	await walk.shot('1-today');
	await walk.press('Continue');

	for (let n = 0; n < REVIEWS_WALKED; n++) {
		expect(await walk.screen()).toBe('card');
		await walk.expectPlainWords();
		const lines = await walk.lines();
		expect(lines).not.toContain('New word');
		expect(lines).not.toContain('New grammar');
		expect(Object.values(QUESTIONS).some((asked) => lines.includes(asked))).toBe(true);
		if (n === 0) await walk.shot('2-card');
		await walk.press('Show');
		if (lines.includes(QUESTIONS.word)) await walk.expectNoReadingOverTheWord();
		if (n === 0) await walk.shot('3-card-answer');
		await walk.press(n === 2 ? 'Fail' : 'Pass');
		if (n === 4) await walk.phone.getByRole('button', { name: 'Undo' }).click();
	}

	await walk.phone.getByRole('link', { name: 'Today' }).first().click();
	await walk.shot('4-today-after');
	await walk.end();
});

test('library: a real text read on, an item looked up, the next text', async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	await walk.openBoth('/library');

	// The text opens on the line before its stretch, which a dimension line in the margin spans.
	const lines = phone.locator('main .script .line');
	const opened = await lines.count();
	expect(opened).toBeGreaterThanOrEqual(3);
	await expect(phone.locator('main .measure')).toHaveText(/^\d+ in a row$/);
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

	// The day's reading ends with whichever text its words run out in, said once.
	let ended = false;
	const press = async (name: string): Promise<void> => {
		await walk.pressBoth(name);
		ended ||= (await walk.lines()).includes(DAY_DONE);
	};

	// Next text, or Read on where the text goes on past its stretch, records the lines shown as
	// read in their text.
	const read = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	const readOn = phone.getByRole('button', { name: 'Read on' });
	const rest = (await readOn.count()) > 0;
	await press(rest ? 'Read on' : 'Next text');
	const recorded = (await read).postDataJSON() as { payload: { kind: string; text?: string } }[];
	expect(recorded.length).toBeGreaterThanOrEqual(3);
	expect(recorded.every((event) => event.payload.kind === 'read' && event.payload.text)).toBe(true);

	// Read on shows the rest of a text, and then it can no longer be skipped.
	let shown = opened;
	if (!rest) {
		for (let n = 0; n < TEXTS_TO_READ_ON && (await readOn.count()) === 0; n++) {
			await press('Next text');
		}
		shown = await lines.count();
		await press('Read on');
	}
	expect(await lines.count()).toBeGreaterThan(shown);
	await expect(phone.getByRole('button', { name: 'Another text' })).toHaveCount(0);
	await walk.snap('library-3-read-on');
	await press('Next text');

	// The next text, which Another text skips for good.
	const first = await lines.first().innerText();
	await walk.snap('library-4-next-text');
	const skipped = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.pressBoth('Another text');
	expect((await skipped).postData()).toContain('skipped');
	await expect(lines.first()).not.toHaveText(first);

	// This reads wrong hides a text for good too, and says what becomes of it.
	const wrong = await lines.first().innerText();
	const flagged = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await walk.pressBoth('This reads wrong');
	expect((await flagged).postData()).toContain('reads-wrong');
	await expect(lines.first()).not.toHaveText(wrong);
	await expect(
		phone.getByText('That text will not be shown to you again.', { exact: false })
	).toBeVisible();
	await walk.snap('library-5-reads-wrong');

	for (let n = 0; n < PRESSES_TO_END_DAY && !ended; n++) {
		await press((await readOn.count()) > 0 ? 'Read on' : 'Next text');
	}
	expect(ended).toBe(true);
	await expect(phone.locator('header span')).toHaveCount(0);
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
