/**
 * A learner walking through the app on a phone, recorded, with the same screens taken at
 * desktop width. Screenshots go to `screenshots/`, the phone recording to `test-results/`.
 */

import {
	devices,
	expect,
	type Browser,
	type BrowserContext,
	type Locator,
	type Page
} from '@playwright/test';

import type { Next, Step } from '../src/api/client';
import { DONE } from '../src/features/study/wording';
import { address, type Learner } from './learners';

// The learner's devices keep a time zone other than the server's default, as most will.
export const ZONE = 'Europe/Istanbul';
const PHONE = { ...devices['iPhone 13'], timezoneId: ZONE };
const DESKTOP = { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, timezoneId: ZONE };
// A person's pace, so the recording can be followed.
const LOOK = 1200;
const EMAIL = 'learner@example.com';
const PASSWORD = 'learner';

// Taps leave a fading ring in the recording.
const SHOW_TAPS = `
document.addEventListener('pointerdown', (e) => {
	const ring = document.createElement('div');
	ring.style.cssText = 'position:fixed;z-index:99999;pointer-events:none;width:44px;height:44px;' +
		'margin:-22px 0 0 -22px;border-radius:50%;background:rgba(200,40,40,.35);transition:opacity .5s;' +
		'left:' + e.clientX + 'px;top:' + e.clientY + 'px';
	document.body.appendChild(ring);
	requestAnimationFrame(() => { ring.style.opacity = '0'; });
	setTimeout(() => ring.remove(), 600);
}, true);
`;

// For machines without a Japanese serif: JAPANESE_FONT names a font file to use as one.
const JAPANESE_FONT = `
document.addEventListener('DOMContentLoaded', () => {
	const style = document.createElement('style');
	style.textContent = "@font-face { font-family: 'Noto Serif JP'; src: url('/japanese-font'); }";
	document.head.appendChild(style);
});
`;

// Node's environment, declared here rather than through a dependency for one variable.
declare const process: { env: Record<string, string | undefined> };

export type Screen = 'card' | 'answer' | 'page' | 'done';

export class Walk {
	// The step the phone was sent last, which says what a card offers to pick.
	private step: Step | undefined;

	private constructor(
		readonly phone: Page,
		readonly desktop: Page,
		private readonly contexts: BrowserContext[],
		private readonly shots: string,
		readonly base: string
	) {}

	static async start(browser: Browser, learner: Learner, videos: string): Promise<Walk> {
		const walk = await Walk.newcomer(browser, learner, videos);
		for (const page of [walk.phone, walk.desktop]) await signIn(page, walk.base);
		return walk;
	}

	/** Somebody who opens a learner's server for the first time, in a browser it has never met. */
	static async newcomer(browser: Browser, learner: Learner, videos: string): Promise<Walk> {
		// Only Playwright's own browsers come with what a recording takes.
		const own = process.env['BROWSER_CHANNEL'] === undefined;
		const phone = await browser.newContext({
			...PHONE,
			...(own ? { recordVideo: { dir: videos, size: PHONE.viewport } } : {})
		});
		const desktop = await browser.newContext(DESKTOP);
		for (const context of [phone, desktop]) await prepare(context);

		const walk = new Walk(
			await phone.newPage(),
			await desktop.newPage(),
			[phone, desktop],
			`screenshots/${learner}`,
			address(learner)
		);
		walk.phone.on('response', async (response) => {
			if (response.url().includes('/api/study/next')) {
				walk.step = ((await response.json()) as Next).step;
			}
		});
		return walk;
	}

	/** The phone's screen as it is now, then the same screen at desktop width, brought to the
	 * same state by `again` where opening it is not enough. */
	async shot(name: string, again?: (page: Page) => Promise<void>): Promise<void> {
		await this.phone.waitForTimeout(LOOK);
		await this.phone.screenshot({ path: `${this.shots}/${name}-phone.png` });
		// A phone scrolls inside the screen, so what lies below the keys needs a shot of its own.
		const main = this.phone.locator('main');
		if (await main.evaluate((m) => m.scrollHeight > m.clientHeight)) {
			// Keys held at the bottom must show that the screen runs on below them.
			const keys = main.locator('.actions');
			if ((await keys.count()) > 0) await expect(keys).toHaveClass(/more/);
			await main.evaluate((m) => m.scrollTo(0, m.scrollHeight));
			await this.phone.screenshot({ path: `${this.shots}/${name}-phone-below.png` });
			await main.evaluate((m) => m.scrollTo(0, 0));
		}

		await loading(this.desktop, () => this.desktop.goto(this.phone.url()));
		if ((await this.screen()) === 'answer') {
			const unknown = this.desktop.getByRole('button', { name: "I don't know" });
			const shown = this.desktop.getByRole('button', { name: 'Show' });
			await ((await unknown.count()) > 0 ? unknown : shown).click();
		}
		if (again !== undefined) {
			await again(this.desktop);
			await this.desktop.waitForTimeout(LOOK);
		}
		await this.desktop.screenshot({ path: `${this.shots}/${name}-desktop.png`, fullPage: true });
	}

	/** Opens a place on both screens, for a scene played on both side by side, where what the
	 * learner does changes what opening the place again would show. */
	async openBoth(path: string): Promise<void> {
		for (const page of [this.phone, this.desktop]) {
			await loading(page, () => page.goto(`${this.base}${path}`));
		}
	}

	/** Does the same on both screens. */
	async both(action: (page: Page) => Promise<void>): Promise<void> {
		await this.phone.waitForTimeout(LOOK);
		for (const page of [this.phone, this.desktop]) await action(page);
	}

	/** Presses a key on both screens and waits for what it brings. */
	async pressBoth(name: string): Promise<void> {
		await this.both((page) => loading(page, () => page.getByRole('button', { name }).first().click()));
	}

	/** Both screens as they are, without opening either again. */
	async snap(name: string): Promise<void> {
		await this.phone.waitForTimeout(LOOK);
		await this.phone.screenshot({ path: `${this.shots}/${name}-phone.png` });
		await this.desktop.screenshot({ path: `${this.shots}/${name}-desktop.png`, fullPage: true });
	}

	async screen(page: Page = this.phone): Promise<Screen> {
		const keys = await page.getByRole('button').allInnerTexts();
		if (keys.some((key) => /^(Show|Check)\b/.test(key))) return 'card';
		if (keys.some((key) => /^Pass\b/.test(key))) return 'answer';
		if ((await page.getByRole('status').count()) > 0) return 'answer';
		const text = await page.locator('main').innerText();
		return Object.values(DONE).some((done) => text.includes(done)) ? 'done' : 'page';
	}

	async text(): Promise<string> {
		return this.phone.locator('main').innerText();
	}

	/** The phone screen's lines of text. */
	async lines(): Promise<string[]> {
		return (await this.text()).split('\n').map((line) => line.trim());
	}

	/** Opens one of the app's places on the phone. */
	async open(path: string): Promise<void> {
		await loading(this.phone, () => this.phone.goto(`${this.base}${path}`));
	}

	/** Presses a key on the phone and waits for the next screen it asks the server for. */
	async press(name: string): Promise<void> {
		await this.phone.waitForTimeout(LOOK);
		// What another button says of itself may have the name inside it.
		const key = this.phone.getByRole('button', { name: new RegExp(`^${name}`) }).first();
		await loading(this.phone, () => key.click());
	}

	/** Whether the app marks the phone's card, and not the learner. */
	marks(): boolean {
		return this.step?.kind === 'card' && (this.step.picks.length > 0 || this.step.types !== null);
	}

	/** How the word on the phone's card is read, where that is asked to be typed. */
	private reading(): string | undefined {
		if (this.step?.kind !== 'card' || this.step.types !== 'reading') return undefined;
		return this.step.item.kind === 'word' ? this.step.item.readings[0] : undefined;
	}

	/** The word the phone's card asks to be typed, as its sentence has it; none for any other step. */
	wanted(): string | undefined {
		if (this.step?.kind !== 'card' || this.step.types !== 'word') return undefined;
		const { gap, passage } = this.step;
		return gap === null ? undefined : passage?.text.slice(gap.start, gap.end);
	}

	/** Types into the phone's field, a letter at a time as a keyboard does, and presses Enter. */
	async type(text: string): Promise<void> {
		await this.phone.waitForTimeout(LOOK);
		await this.phone.locator('main input').pressSequentially(text);
		await loading(this.phone, () => this.phone.keyboard.press('Enter'));
	}

	/** Turns a card over in place: shows its answer, types the word asked for or says it is not
	 * known, or opens its choices and picks each question's right one, or its first wrong one.
	 * Nothing may be picked before the choices are opened. */
	async turn(right: boolean): Promise<void> {
		const wanted = this.wanted();
		if (wanted !== undefined) {
			if (right) await this.type(wanted);
			else await this.phone.getByRole('button', { name: "I don't know" }).click();
			await expect(this.phone.getByRole('status')).toContainText(right ? 'Right.' : "isn't a fail");
			return;
		}

		const reading = this.reading();
		if (reading !== undefined) {
			if (right) await this.type(reading);
			else await this.phone.getByRole('button', { name: "I don't know" }).click();
			await expect(this.phone.getByRole('status')).toContainText(right ? 'Read right.' : 'comes back');
			return;
		}

		await this.phone.waitForTimeout(LOOK);
		const picks = this.step?.kind === 'card' ? this.step.picks : [];
		await expect(this.phone.locator('main .picker')).toHaveCount(0);
		await this.phone.getByRole('button', { name: 'Show' }).click();
		if (picks.length === 0) {
			await this.phone.getByRole('button', { name: 'Pass' }).waitFor();
			return;
		}

		await expect(this.phone.locator('main .picker')).toHaveCount(picks.length);
		for (const [n, pick] of picks.entries()) {
			const choice = right ? pick.right : (pick.wrong[0]?.text ?? pick.right);
			await this.phone.waitForTimeout(LOOK);
			await this.phone.locator('main .picker').nth(n).getByText(choice, { exact: true }).click();
		}
		await expect(this.phone.getByRole('status')).toContainText(right ? 'Right.' : 'You picked');
	}

	/** Goes on from a card's answer: the learner's own mark, or what the app made of the picks. */
	async mark(passed: boolean): Promise<void> {
		const read = this.reading() !== undefined && passed;
		const told = (await this.phone.getByRole('status').count()) > 0 && !read;
		await this.press(told ? 'Continue' : passed ? 'Pass' : 'Fail');
	}

	/** The things no screen may show a learner: names from the code, source numbers and the
	 * marks lessons are written in. Sources are named only in the Library (v1). */
	async expectPlainWords(sourceNamed = false): Promise<void> {
		const lines = (await this.lines()).map((line) => line.toLowerCase());
		expect(lines).not.toContain('recognize');
		expect(lines).not.toContain('sentence');
		expect(lines.join(' ')).not.toMatch(/\d{5,}|##|\*\*|\]\(/);
		if (!sourceNamed) expect(lines.join(' ')).not.toContain('tatoeba');
	}

	/** A word card's answer shows the word's reading once, not over the word in its sentence. */
	async expectNoReadingOverTheWord(): Promise<void> {
		await expect(this.phone.locator('main mark rt')).toHaveCount(0);
	}

	async end(): Promise<void> {
		for (const context of this.contexts) await context.close();
	}
}

async function prepare(context: BrowserContext): Promise<void> {
	await context.addInitScript(SHOW_TAPS);
	const font = process.env['JAPANESE_FONT'];
	if (font !== undefined) {
		await context.route('**/japanese-font', (route) => route.fulfill({ path: font }));
		await context.addInitScript(JAPANESE_FONT);
	}
}

/** One of the day's steps on Today. */
export function stepOf(page: Page, name: string): Locator {
	const steps = page.getByRole('list', { name: "The day's work" });
	return steps.getByRole('listitem').filter({ hasText: name });
}

/** Whether the screen opened on an element: as near its top as the page lets it come. */
export async function openedOn(element: Locator): Promise<boolean> {
	return element.evaluate((shown) => {
		let screen = shown.parentElement;
		while (screen !== null && !['auto', 'scroll'].includes(getComputedStyle(screen).overflowY)) {
			screen = screen.parentElement;
		}
		const scroller = screen ?? document.documentElement;
		const top = shown.getBoundingClientRect().top - (screen?.getBoundingClientRect().top ?? 0);
		const margin = parseFloat(getComputedStyle(shown).scrollMarginTop);
		const atEnd = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1;
		return Math.abs(top - margin) < 2 || (atEnd && top > margin);
	});
}

async function signIn(page: Page, base: string): Promise<void> {
	await page.goto(`${base}/sign-in`);
	await page.getByLabel('Email').fill(EMAIL);
	await page.getByLabel('Password').fill(PASSWORD);
	await loading(page, () => page.getByRole('button', { name: 'Sign in' }).click());
}

/** Does what leads to a new screen, then waits until the screen has drawn what the server sent. */
export async function loading(page: Page, action: () => Promise<unknown>): Promise<void> {
	const answered = page.waitForResponse((r) =>
		/\/api\/(study\/(next|typed|reading)|today|reader\/next|dictionary|settings)/.test(r.url())
	);
	await action();
	await answered;
	await page.waitForFunction(() => {
		const keys = [...document.querySelectorAll<HTMLButtonElement>('main button')];
		// Check stays off until something is typed.
		return keys.every((key) => !key.disabled || key.innerText.startsWith('Check'));
	});
	await page.evaluate(() => new Promise((drawn) => requestAnimationFrame(drawn)));
	await page.evaluate(() => document.fonts.ready);
}
