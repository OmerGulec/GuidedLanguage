/** The server's API. Expected outcomes are in the return types; a failed request throws. */

import type { components } from './schema';

type Schemas = components['schemas'];
export type Today = Schemas['Today'];
export type DayList = Schemas['DayList'];
export type DayCard = DayList['groups'][number]['cards'][number];
export type DayPart = DayList['groups'][number]['name'];
/** The list behind a number of Today. */
export type DayShow = DayList['show'];
export type Miss = Schemas['Miss'];
/** Where a learner met a word they added. */
export type Met = Schemas['Met'];
export type Added = Schemas['Added'];
/** How what was typed reads a word. */
export type ReadAs = Schemas['ReadSo']['read'];
export type Next = Schemas['Next'];
export type Reading = Schemas['Reading'];
export type TextOffer = Schemas['TextOffer'];
export type Question = Schemas['Question'];
export type TextView = Schemas['TextView'];
export type Unmet = Reading['unmet'][string];
export type Line = Schemas['LineView'];
export type Step = Next['step'];
export type Passage = Schemas['PassageView'];
export type Word = Schemas['WordView'];
export type Grammar = Schemas['GrammarView'];
export type Example = Schemas['Example'];
export type Span = Schemas['Span'];
export type Part = 'lessons' | 'reviews' | 'new';
export type Payload = Schemas['Event']['payload'];
/** What the server says of a word typed into a sentence. */
export type Judged = Schemas['Right'] | Schemas['Another'];
export type Progress = Schemas['Progress'];
export type StudyDay = Schemas['StudyDay'];
/** How many answers there are to save, and when they last were. */
export type AnswersKept = Schemas['AnswersKept'];
export type Settings = Schemas['LearnerSettings'];
export type Overview = Schemas['Overview'];
export type Counts = Schemas['Counts'];
export type Standing = Schemas['WordRow']['standing'];
export type GrammarRow = Schemas['GrammarRow'];
export type ItemRow = Schemas['WordRow'] | GrammarRow;
export type WordList = Schemas['WordList'];
export type WordPart = Schemas['WordPart'];
export type GrammarList = Schemas['GrammarList'];
export type GrammarSection = Schemas['GrammarSection'];
export type OftenMissed = Schemas['OftenMissed'];
export type Found = Schemas['Found'];
export type WordItem = Schemas['WordItem'];
export type GrammarItem = Schemas['GrammarItem'];
export type Item = WordItem | GrammarItem;
/** What a list of the Dictionary holds: everything, all that was learned, or one standing. */
export type Show = 'all' | 'learned' | Standing;

/** The spelling of a word marked known elsewhere than where it stands in a text. */
export const NOT_TOLD = '';

export const SIGNED_OUT = 'signed out';
export type SignedOut = typeof SIGNED_OUT;

const UNAUTHORIZED = 401;
const JSON_HEADERS = { 'Content-Type': 'application/json' };

async function call(path: string, init: RequestInit = {}): Promise<Response | SignedOut> {
	const response = await fetch(path, init);
	if (response.status === UNAUTHORIZED) return SIGNED_OUT;
	if (!response.ok) throw new Error(`${init.method ?? 'GET'} ${path} answered ${response.status}`);
	return response;
}

async function read<T>(path: string): Promise<T | SignedOut> {
	const response = await call(path);
	return response === SIGNED_OUT ? response : ((await response.json()) as T);
}

export async function signIn(email: string, password: string): Promise<'signed in' | 'refused'> {
	const response = await call('/api/session', {
		method: 'POST',
		headers: JSON_HEADERS,
		body: JSON.stringify({ email, password })
	});
	return response === SIGNED_OUT ? 'refused' : 'signed in';
}

export async function signOut(): Promise<void> {
	await call('/api/session', { method: 'DELETE' });
}

export function today(): Promise<Today | SignedOut> {
	return read<Today>('/api/today');
}

/** The list behind a number of Today, or the words or the grammar of it alone. */
export function dayList(
	show: DayShow,
	of: 'words' | 'grammar' | null
): Promise<DayList | SignedOut> {
	return read<DayList>(`/api/today/list?show=${show}${of === null ? '' : `&of=${of}`}`);
}

export function nextStep(part: Part): Promise<Next | SignedOut> {
	return read<Next>(`/api/study/next?part=${part}`);
}

export async function judge(word: string, typed: string): Promise<Judged | SignedOut> {
	const response = await call('/api/study/typed', {
		method: 'POST',
		headers: JSON_HEADERS,
		body: JSON.stringify({ word, typed })
	});
	return response === SIGNED_OUT ? response : ((await response.json()) as Judged);
}

export async function judgeReading(
	word: string,
	spelling: string,
	typed: string
): Promise<ReadAs | SignedOut> {
	const response = await call('/api/study/reading', {
		method: 'POST',
		headers: JSON_HEADERS,
		body: JSON.stringify({ word, spelling, typed })
	});
	if (response === SIGNED_OUT) return response;
	return ((await response.json()) as { read: ReadAs }).read;
}

export function nextReading(): Promise<Reading | SignedOut> {
	return read<Reading>('/api/reader/next');
}

/** How the next reading starts. */
export function readingStart(): Promise<Schemas['Start'] | SignedOut> {
	return read<Schemas['Start']>('/api/reader/start');
}

export function dictionary(): Promise<Overview | SignedOut> {
	return read<Overview>('/api/dictionary');
}

export function wordList(show: Show): Promise<WordList | SignedOut> {
	return read<WordList>(`/api/dictionary/words?show=${show}`);
}

export function grammarList(show: Show): Promise<GrammarList | SignedOut> {
	return read<GrammarList>(`/api/dictionary/grammar?show=${show}`);
}

export function oftenMissed(): Promise<OftenMissed[] | SignedOut> {
	return read<OftenMissed[]>('/api/dictionary/often-missed');
}

export function search(typed: string): Promise<Found | SignedOut> {
	return read<Found>(`/api/dictionary/search?typed=${encodeURIComponent(typed)}`);
}

/** An item with its page; null where the Dictionary has none by that id. */
export function dictionaryItem(id: string): Promise<Item | null | SignedOut> {
	return read<Item | null>(`/api/dictionary/items/${encodeURIComponent(id)}`);
}

/** How far the learner has come. */
export function progress(): Promise<Progress | SignedOut> {
	return read<Progress>('/api/progress');
}

export function answersKept(): Promise<AnswersKept | SignedOut> {
	return read<AnswersKept>('/api/answers');
}

/** A file with all the learner's answers. */
export async function copyOfAnswers(): Promise<Blob | SignedOut> {
	const response = await call('/api/answers/copy');
	return response === SIGNED_OUT ? response : await response.blob();
}

export function settings(): Promise<Settings | SignedOut> {
	return read<Settings>('/api/settings');
}

export async function saveSettings(changed: Settings): Promise<Settings | SignedOut> {
	const response = await call('/api/settings', {
		method: 'PUT',
		headers: JSON_HEADERS,
		body: JSON.stringify(changed)
	});
	return response === SIGNED_OUT ? response : ((await response.json()) as Settings);
}

/** Records what the learner did; returns the event's id, or that the server's clock disagrees. */
export async function record(payload: Payload): Promise<string | 'clock ahead' | SignedOut> {
	const ids = await recordAll([payload]);
	if (ids === SIGNED_OUT) return ids;
	return ids[0] ?? 'clock ahead';
}

/** Records several things the learner did at once, such as the lines of a text read; returns
 * the events' ids, none if the server's clock disagrees. */
export async function recordAll(payloads: Payload[]): Promise<string[] | SignedOut> {
	const at = new Date().toISOString();
	const events = payloads.map((payload) => ({ id: crypto.randomUUID(), at, payload }));
	const response = await call('/api/events', {
		method: 'POST',
		headers: JSON_HEADERS,
		body: JSON.stringify(events)
	});
	if (response === SIGNED_OUT) return response;

	const received = (await response.json()) as Schemas['Received'];
	return received.refused.length > 0 ? [] : events.map((event) => event.id);
}
