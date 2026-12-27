/** The server's API. Expected outcomes are in the return types; a failed request throws. */

import type { components } from './schema';

type Schemas = components['schemas'];
export type Today = Schemas['Today'];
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
export type Settings = Schemas['LearnerSettings'];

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

export function nextStep(part: Part): Promise<Next | SignedOut> {
	return read<Next>(`/api/study/next?part=${part}`);
}

export function nextReading(): Promise<Reading | SignedOut> {
	return read<Reading>('/api/reader/next');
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
