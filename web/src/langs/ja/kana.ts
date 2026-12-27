/** Latin letters turned into kana as they are typed. */

import { toKana } from 'wanakana';

/** What stands in a field that is typed in: a last n waits for the letter after it. */
export function asTyped(text: string): string {
	return toKana(text.toLowerCase(), { IMEMode: true });
}

/** The same once nothing more comes: hon is ほん. */
export function finished(text: string): string {
	return toKana(text.toLowerCase()).trim();
}
