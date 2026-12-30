/** The arithmetic of a graph of days: the scale, the bars and the names of days under them. */

export const WEEK = 7;
/** Past so many days a bar for each would be a hair wide, so it stands for a week. */
export const MOST_BARS = 100;
/** Up to so many days, the weeks are named; past them, the months. */
const NAMED_BY_WEEK = 6 * WEEK;
/** What the axis of the work may end at; the last one is passed only by its own top. */
const WORK_SCALES = [10, 20, 50, 100, 200, 300];
const SHARE_SCALES = [10, 20, 30, 40, 60, 80, 100];
/** A day a little over the axis draws a little over it. */
const OVER = 1.05;

export interface Work {
	done: number;
	missed: number;
}

export interface Tick {
	/** The day it stands under, counted from the first. */
	at: number;
	name: string;
}

export function shareScale(top: number): number {
	return SHARE_SCALES.find((scale) => top <= scale) ?? 100;
}

export function workScale(top: number): number {
	return WORK_SCALES.find((scale) => top <= scale * OVER) ?? Math.ceil(top / 100) * 100;
}

/** What each bar shows: a day, or the mean day of a week. */
export function bars(days: Work[]): { span: number; bars: Work[] } {
	if (days.length <= MOST_BARS) return { span: 1, bars: days };
	const weeks: Work[] = [];
	for (let start = 0; start < days.length; start += WEEK) {
		const week = days.slice(start, start + WEEK);
		weeks.push({
			done: mean(week.map((day) => day.done)),
			missed: mean(week.map((day) => day.missed))
		});
	}
	return { span: WEEK, bars: weeks };
}

function mean(numbers: number[]): number {
	return numbers.reduce((sum, number) => sum + number, 0) / numbers.length;
}

/** The days named: each day of a first week, then the first of every week, then of every month. */
export function ticks(days: string[]): Tick[] {
	const byMonth = days.length > NAMED_BY_WEEK;
	const step = days.length <= WEEK ? 1 : WEEK;
	return days.flatMap((day, at) => {
		const date = new Date(`${day}T12:00`);
		const number = date.getDate();
		if (byMonth) {
			if (number === 1) return [{ at, name: date.toLocaleDateString('en-GB', { month: 'long' }) }];
			return at === 0 ? [{ at, name: dayAndMonth(date) }] : [];
		}
		if (at % step !== 0) return [];
		return [{ at, name: at === 0 || number <= step ? dayAndMonth(date) : `${number}` }];
	});
}

function dayAndMonth(date: Date): string {
	return date.toLocaleDateString('en-GB', { day: 'numeric', month: 'long' });
}
