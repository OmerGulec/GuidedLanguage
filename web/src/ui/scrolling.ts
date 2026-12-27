/** A wide screen scrolls the whole page, a phone what stands above its bar of places. */

const inside = (): Element | null => document.querySelector('main');

export function scrolled(): number {
	return Math.max(scrollY, inside()?.scrollTop ?? 0);
}

export function scrollDownTo(top: number): void {
	inside()?.scrollTo(0, top);
	scrollTo(0, top);
}
