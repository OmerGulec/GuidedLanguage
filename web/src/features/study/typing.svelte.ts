import { judge, SIGNED_OUT, type Judged, type SignedOut } from '../../api/client';
import { finished } from '../../langs/ja/kana';

const MOST_TRIES = 2;

/** A typing question as it is answered. The server says of each try whether it is the word, and
 * another word gets one more. */
export class Typing {
	/** What stands in the field. */
	text = $state('');
	tries = $state<string[]>([]);
	/** What was said of the last try. */
	judged = $state<Judged | null>(null);

	readonly right = $derived(this.judged?.kind === 'right');
	readonly over = $derived(this.right || this.tries.length === MOST_TRIES);

	constructor(private readonly card: string) {}

	async check(): Promise<void | SignedOut> {
		const typed = finished(this.text);
		if (typed === '') return;
		const judged = await judge(this.card, typed);
		if (judged === SIGNED_OUT) return judged;

		this.judged = judged;
		this.tries = [...this.tries, typed];
		this.text = '';
	}
}
