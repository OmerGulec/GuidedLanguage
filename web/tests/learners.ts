/** The named learners the walkthrough runs as (012), each on its own dev server. */
export const LEARNERS = { 'day-zero': 8101, 'three-months': 8102 } as const;

export type Learner = keyof typeof LEARNERS;

export function address(learner: Learner): string {
	return `http://127.0.0.1:${LEARNERS[learner]}`;
}
