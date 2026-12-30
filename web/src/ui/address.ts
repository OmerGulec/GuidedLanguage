/** Where the one page of a word or grammar point is (005). */
export function itemHref(id: string, met?: MetIn): string {
	const page = `/dictionary/${encodeURIComponent(id)}`;
	if (met === undefined) return page;
	return `${page}?${new URLSearchParams({ sentence: met.sentence, spelling: met.spelling ?? '' })}`;
}

/** The sentence a word was found in, which its page keeps if the learner chooses it there. */
export interface MetIn {
	sentence: string;
	/** Null where the sentence has it in kana. */
	spelling: string | null;
}

export function metIn(address: Pick<URLSearchParams, 'get'>): MetIn | null {
	const sentence = address.get('sentence');
	return sentence === null ? null : { sentence, spelling: address.get('spelling') || null };
}
