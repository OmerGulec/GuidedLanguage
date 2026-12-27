import { goto } from '$app/navigation';

import { SIGNED_OUT, type SignedOut } from '../../api/client';

/** What the server answers; undefined once the learner is on the way to sign in. */
export async function answered<T>(request: Promise<T | SignedOut>): Promise<T | undefined> {
	const found = await request;
	if (found !== SIGNED_OUT) return found;
	await goto('/sign-in');
	return undefined;
}
