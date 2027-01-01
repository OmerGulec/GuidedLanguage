/** A wide screen scrolls the whole page, a phone what stands above its bar of places. */

const inside = (): Element | null => document.querySelector('main');

export function scrolled(): number {
	return Math.max(scrollY, inside()?.scrollTop ?? 0);
}

export function scrollDownTo(top: number): void {
	inside()?.scrollTo(0, top);
	scrollTo(0, top);
}

/** Shows an entry from its start in the place it opens in, a sheet or the room beside the text, which
 * may have been scrolled down the one before. */
export function fromItsStart(entry: HTMLElement): void {
	const place = entry.closest('.sheet, .room');
	const first = place?.firstElementChild;
	if (place == null || first == null) return;
	place.scrollTop = entry.getBoundingClientRect().top - first.getBoundingClientRect().top;
}

const HEARD = { capture: true, passive: true };

// The length the page is held to, in pixels.
let held = 0;

/** Keeps everything on the screen in its place while something in the page closes: the page stays as
 * long as the screen reaches down it, and gives that room back as the learner scrolls up. */
export function holdPlace(): void {
	const page = content();
	if (page === null || scrolled() === 0) return;
	hold(page, reached(page));
	addEventListener('scroll', giveBack, HEARD);
}

function giveBack(): void {
	const page = content();
	if (page === null) return;

	const longer = page.offsetHeight > held;
	if (longer || scrolled() === 0) {
		page.style.minHeight = '';
		removeEventListener('scroll', giveBack, HEARD);
	} else {
		hold(page, Math.min(held, reached(page)));
	}
}

const content = (): HTMLElement | null => document.querySelector('main > *');

/** How far down the page the screen reaches. */
function reached(page: HTMLElement): number {
	const bottom = Math.min(innerHeight, inside()?.getBoundingClientRect().bottom ?? innerHeight);
	return Math.ceil(bottom - page.getBoundingClientRect().top);
}

function hold(page: HTMLElement, length: number): void {
	held = length;
	page.style.minHeight = `${length}px`;
}
