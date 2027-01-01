import { judgeReading, SIGNED_OUT, type ReadAs, type SignedOut } from '../../api/client';
import { finished } from '../../langs/ja/kana';

const MOST_TRIES = 2;

/** How a word is read, as it is typed. The server says of each try whether it is right; what is no
 * reading, or another word's, gets one more, and any other wrong one is a miss. */
export class Reading {
	/** What stands in the field. */
	text = $state('');
	tries = $state<string[]>([]);
	/** What was said of the last try. */
	judged = $state<ReadAs | null>(null);

	readonly right = $derived(this.judged === 'right' || this.judged === 'usual');
	readonly over = $derived(
		this.right || this.judged === 'wrong' || this.tries.length === MOST_TRIES
	);

	constructor(
		private readonly word: string,
		private readonly spelling: string
	) {}

	async check(): Promise<void | SignedOut> {
		const typed = finished(this.text);
		if (typed === '') return;
		const judged = await judgeReading(this.word, this.spelling, typed);
		if (judged === SIGNED_OUT) return judged;

		this.judged = judged;
		this.tries = [...this.tries, typed];
		this.text = '';
	}
}
