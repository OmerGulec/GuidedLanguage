import { SIGNED_OUT, type SignedOut } from './client';
import { enter } from './entrance';

/** What the server answers; undefined once the learner is on the way to sign in. */
export async function answered<T>(request: Promise<T | SignedOut>): Promise<T | undefined> {
	const found = await request;
	if (found !== SIGNED_OUT) return found;
	await enter();
	return undefined;
}
