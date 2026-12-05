import { expect, test, type Page } from '@playwright/test';

import { QUESTIONS } from '../src/features/study/wording';
import { Walk } from './walk';

const REVIEWS_WALKED = 8;
const LONGEST_NEW = 40;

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

test("library: a passage read, an item looked up, the day's reading counted down", async ({
	browser
}, info) => {
	const walk = await Walk.start(browser, 'three-months', info.outputPath('video'));
	const phone = walk.phone;
	await walk.open('/library');

	await expect(phone.locator('main p[lang=ja]')).toBeVisible();
	await walk.expectPlainWords(true);
	await expect(phone.getByRole('link', { name: /^From / })).toHaveAttribute('href', /^https:/);
	await walk.shot('library-1-passage');

	// A tap shows what was tapped and is recorded as a lookup.
	const tap = async (page: Page): Promise<void> => {
		const unknown = page.locator('main [role=button].unknown');
		const any = page.locator('main [role=button]');
		await ((await unknown.count()) > 0 ? unknown : any).first().click();
	};
	const lookup = phone.waitForRequest((r) => r.url().endsWith('/api/events'));
	await tap(phone);
	expect((await lookup).postData()).toContain('looked-up');
	const shown = await walk.lines();
	expect(['Word', 'Grammar', 'Grammar you have not met yet.'].some((l) => shown.includes(l))).toBe(
		true
	);
	await walk.expectPlainWords(true);
	await walk.shot('library-2-looked-up', tap);

	await phone.getByRole('button', { name: "I didn't get this" }).click();
	await expect(phone.getByText('Noted.')).toBeVisible();
	await phone.getByRole('button', { name: 'Show translation' }).click();
	await walk.shot('library-3-translation', async (page) => {
		await page.getByRole('button', { name: 'Show translation' }).click();
	});

	// The day's reading counts down to its end, and the Library reads on.
	const left = phone.locator('header span');
	const first = Number((await left.innerText()).split(' ')[0]);
	expect(first).toBeGreaterThan(0);
	for (let n = first; n > 0; n--) {
		await expect(left).toHaveText(`${n} left today`);
		await walk.press('Done');
	}
	await expect(left).toHaveCount(0);
	expect(await walk.lines()).toContain("That was the day's reading. Read on as long as you like.");
	await walk.shot('library-4-reading-done');

	const today = await phone.request.get(new URL('/api/today', phone.url()).href);
	expect((await today.json()).reading).toBe(0);
	await walk.end();
});
