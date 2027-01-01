import { expect, test, type Locator, type Page } from '@playwright/test';

import type { PastedBefore, Settings, Today } from '../src/api/client';
import { FROM_YOUR_LIST } from '../src/features/study/wording';
import { loading, stepOf, Walk, ZONE } from './walk';

// The scenes share a server with others, whose learners they must leave alone.
const LEARNER = 'day-zero';
const PASSWORD = 'neko to terebi';
const KNOWN = ['わたし', 'ねこ', 'みず', 'ほん', 'はし', 'き', 'がっこう', 'くるま', 'えき', 'トム'];
const DAY = 24 * 60 * 60 * 1000;
// Every mark of a list is checked within three weeks.
const CHECKED_WITHIN = 21;

function email(): string {
	return `newcomer-${Date.now()}@example.com`;
}

async function opened(page: Page, title: string): Promise<void> {
	await expect(page.getByRole('heading', { level: 1, name: title, exact: true })).toBeVisible();
}

const key = (page: Page, name: string): Locator => page.getByRole('button', { name, exact: false });

async function makeAccount(page: Page, address: string): Promise<void> {
	await page.getByLabel('Email').fill(address);
	await page.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await page.getByLabel('Password again').fill(PASSWORD);
	await key(page, 'Continue').click();
}

async function api<T>(walk: Walk, path: string): Promise<T> {
	return (await (await walk.phone.request.get(new URL(path, walk.base).href)).json()) as T;
}

test('start: the first screen, an account, a list of known words, and the first day', async ({
	browser
}, info) => {
	const walk = await Walk.newcomer(browser, LEARNER, info.outputPath('video'));
	const { phone } = walk;
	const main = phone.locator('main');
	const box = phone.getByLabel('Your words');

	// Whoever is new here is told what the app is, and that it needs kana.
	await phone.goto(walk.base);
	await opened(phone, 'GuidedLanguage');
	await expect(phone.getByRole('navigation')).toHaveCount(0);
	await walk.expectPlainWords();
	await phone.screenshot({ path: 'screenshots/start/1-welcome-phone.png' });
	await walk.desktop.goto(walk.base);
	await opened(walk.desktop, 'GuidedLanguage');
	await walk.desktop.screenshot({ path: 'screenshots/start/1-welcome-desktop.png' });
	await key(phone, 'Not yet').click();
	await opened(phone, 'Learn hiragana and katakana first');
	await phone.screenshot({ path: 'screenshots/start/1b-not-yet-phone.png' });
	await key(phone, 'Back').click();
	await key(phone, 'Yes, I can').click();

	// What is wrong with an account is told on the spot, and nothing is made.
	await opened(phone, 'Make an account');
	await phone.getByLabel('Email').fill('learner@example.com');
	await phone.getByLabel('Password', { exact: true }).fill(PASSWORD);
	await phone.getByLabel('Password again').fill('neko');
	await phone.getByLabel('Password again').blur();
	await expect(main).toContainText('The two passwords are not the same.');
	await phone.screenshot({ path: 'screenshots/start/2-passwords-differ-phone.png' });
	await phone.getByLabel('Password again').fill(PASSWORD);
	await expect(main).not.toContainText('The two passwords are not the same.');
	await key(phone, 'Continue').click();
	await expect(phone.getByRole('alert').filter({ hasText: 'That email has an account' })).toBeVisible();
	await expect(main.getByRole('link', { name: 'Sign in' })).toHaveAttribute('href', '/sign-in');
	await makeAccount(phone, email());

	await opened(phone, 'Words you know');
	expect((await api<Settings>(walk, '/api/settings')).zone).toBe(ZONE);
	await phone.screenshot({ path: 'screenshots/start/3-words-phone.png' });

	// An empty box and a list in English stay where they are, and say so.
	await key(phone, 'Find them').click();
	await expect(main).toContainText('There is nothing in the box yet.');
	await box.fill('dog\ncat\nto eat\nwater');
	await key(phone, 'Find them').click();
	await expect(main).toContainText('There is no Japanese in this list.');
	await expect(box).toHaveValue('dog\ncat\nto eat\nwater');
	await phone.screenshot({ path: 'screenshots/start/3b-english-phone.png' });

	// Every line has its word, and はし may be more than one: each box counts by itself.
	await box.fill(KNOWN.join('\n'));
	await key(phone, 'Find them').click();
	await expect(main).toContainText(`${KNOWN.length - 1} words found`);
	await expect(main).toContainText('The most common one is ticked. Tick every one you know.');
	await walk.expectPlainWords();
	const hashi = main.getByRole('group', { name: 'はし' }).getByRole('checkbox');
	await expect(hashi.first()).toBeChecked();
	await expect(hashi.nth(1)).not.toBeChecked();
	await hashi.nth(1).check();
	await expect(hashi.first()).toBeChecked();
	await expect(main).toContainText(`${KNOWN.length} words found`);
	await hashi.first().uncheck();
	await expect(hashi.nth(1)).toBeChecked();
	await expect(main).toContainText(`${KNOWN.length - 1} words found`);
	await expect(main).toContainText('トム');
	await phone.screenshot({ path: 'screenshots/start/4-found-phone.png' });

	// Back leads to the list, still in its box, and what the learner ticked and unticked holds in
	// the list changed.
	await key(phone, 'Change the list').click();
	await expect(box).toHaveValue(KNOWN.join('\n'));
	await phone.goForward();
	await expect(hashi.first()).not.toBeChecked();
	await key(phone, 'Change the list').click();
	await box.fill([...KNOWN, 'いぬ'].join('\n'));
	await key(phone, 'Find them').click();
	await expect(main).toContainText(`${KNOWN.length} words found`);
	await expect(hashi.first()).not.toBeChecked();
	await expect(hashi.nth(1)).toBeChecked();

	// Where the server does not answer once, the same press works when it does again.
	await phone.route('**/api/events', (route) => route.abort(), { times: 1 });
	await key(phone, 'Start learning').click();
	await expect(main).toContainText('The server did not answer as expected.');
	await loading(phone, () => key(phone, 'Start learning').click());
	// Back from the day leads to the list's own screen, and Forward to the day again.
	await phone.goBack();
	await opened(phone, 'Words you know');
	await loading(phone, () => phone.goForward());
	await opened(phone, 'Today');
	const known = phone.getByRole('row', { name: 'Known' }).getByRole('link').first();
	await expect(known).toHaveText(`${KNOWN.length}`);
	await phone.screenshot({ path: 'screenshots/start/5-today-phone.png' });

	// What is known already takes none of the day's places, and the next comes up instead.
	const left = (await api<Today>(walk, '/api/today')).new;
	await walk.open('/new');
	const heading = () => main.locator('[lang=ja]').first().innerText();
	const lesson = await heading();
	await walk.press('I knew this');
	expect(await heading()).not.toBe(lesson);
	expect((await api<Today>(walk, '/api/today')).new).toBe(left);
	await phone.screenshot({ path: 'screenshots/start/6-new-phone.png' });

	// Whoever is signed in sees nothing of the way in.
	for (const path of ['/start', '/start/kana', '/start/account']) {
		await phone.goto(`${walk.base}${path}`);
		await opened(phone, 'Today');
	}

	// Under You the list can be taken back, and another pasted.
	await walk.open('/you');
	await expect(main).toContainText(`${KNOWN.length} words, none asked yet.`);
	await key(phone, 'Take this list back').click();
	await expect(main).toContainText(`Taken back: ${KNOWN.length} words are new again.`);
	expect(await api<PastedBefore[]>(walk, '/api/word-lists')).toEqual([]);
	await phone.getByRole('link', { name: 'Paste a list' }).click();
	await expect(key(phone, 'Skip')).toHaveCount(0);

	// Signed out, this browser is known here, and another is not.
	await walk.open('/you');
	await key(phone, 'Sign out').click();
	await opened(phone, 'Sign in');
	await phone.goto(walk.base);
	await opened(phone, 'Sign in');
	await walk.end();
});

test('start: with no list the day begins at once, and a word of a list is asked as from it', async ({
	browser
}, info) => {
	const walk = await Walk.newcomer(browser, LEARNER, info.outputPath('video'));
	const { phone } = walk;
	await phone.goto(`${walk.base}/start/account`);
	await makeAccount(phone, email());
	await opened(phone, 'Words you know');
	await loading(phone, () => key(phone, 'Skip').click());
	await opened(phone, 'Today');
	await expect(stepOf(phone, 'Reviews')).toContainText('None today');

	// Time does not pass in the walkthrough, so the list was pasted three weeks ago.
	const read = await phone.request.post(new URL('/api/word-lists/read', walk.base).href, {
		data: { text: 'ねこ\nみず' }
	});
	const { id, lines } = (await read.json()) as {
		id: string;
		lines: { words: { row: { id: string } }[] }[];
	};
	const at = new Date(Date.now() - CHECKED_WITHIN * DAY).toISOString();
	const marks = lines.map(({ words }) => ({
		id: `${id}/${words[0]?.row.id}`,
		at,
		payload: { kind: 'marked', item: words[0]?.row.id, status: 'known' }
	}));
	await phone.request.post(new URL('/api/events', walk.base).href, { data: marks });

	await walk.open('/reviews');
	expect(await walk.screen()).toBe('card');
	expect(await walk.lines()).toContain(FROM_YOUR_LIST);
	await phone.screenshot({ path: 'screenshots/start/7-from-your-list-phone.png' });

	// A list pasted where no screen of the app lies behind leads on to You, and not out of the app.
	await walk.open('/you');
	await phone.goto(`${walk.base}/you/words`);
	await phone.getByLabel('Your words').fill('たまご');
	await key(phone, 'Find them').click();
	await loading(phone, () => key(phone, 'Mark them known').click());
	await opened(phone, 'You');
	await walk.end();
});
