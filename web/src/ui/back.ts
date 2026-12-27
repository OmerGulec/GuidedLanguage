import { goto, type AfterNavigate } from '$app/navigation';

// How many screens of the app lie behind this one.
let behind = 0;

export function moved(navigation: AfterNavigate): void {
	if (navigation.type === 'enter') behind = 0;
	else if (navigation.type === 'popstate') behind += navigation.delta;
	else behind += 1;
}

/** To the screen before this one, or to the one given where the learner came straight here. */
export function back(otherwise: string): void {
	if (behind > 0) history.back();
	else void goto(otherwise);
}
