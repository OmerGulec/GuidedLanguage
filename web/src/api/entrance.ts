import { goto } from '$app/navigation';

const SIGNED_IN_BEFORE = 'signed in before';

/** Remembers that somebody was signed in to the app in this browser, and nothing of whom. */
export function rememberSignedIn(): void {
	if (localStorage.getItem(SIGNED_IN_BEFORE) === null) localStorage.setItem(SIGNED_IN_BEFORE, 'yes');
}

/** Where somebody who isn't signed in goes: to Sign in, where this browser has been signed in here
 * before, and in any other to the first screen, which says what the app is. The screen they asked for
 * is no place to go back to. */
export async function enter(): Promise<void> {
	const known = localStorage.getItem(SIGNED_IN_BEFORE) !== null;
	await goto(known ? '/sign-in' : '/start', { replace: true });
}
