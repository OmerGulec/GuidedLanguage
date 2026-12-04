import { expect, test } from '@playwright/test';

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
