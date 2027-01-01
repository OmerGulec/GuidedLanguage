import { goto, type AfterNavigate } from '$app/navigation';

const KEPT = 'behind';

// How many screens of the app lie behind this one.
let behind = 0;

export function moved(navigation: AfterNavigate): void {
	// A step within a screen is no screen of its own, and going back from it is not told here.
	if (navigation.shallow) return;
	if (navigation.type === 'enter') behind = reloaded() ? Number(sessionStorage.getItem(KEPT)) : 0;
	// Back after the page was opened afresh goes to screens that were not counted.
	else if (navigation.type === 'popstate') behind = Math.max(0, behind + navigation.delta);
	else behind += 1;
	sessionStorage.setItem(KEPT, String(behind));
}

function reloaded(): boolean {
	const [opened] = performance.getEntriesByType('navigation');
	return opened instanceof PerformanceNavigationTiming && opened.type === 'reload';
}

/** To the screen before this one, or to the one given where the learner came straight here. */
export function back(otherwise: string): void {
	if (behind > 0) history.back();
	else void goto(otherwise);
}
