import { MediaQuery } from 'svelte/reactivity';

/** Whether the screen is a phone's, as every style that changes there has it. */
export const phone = new MediaQuery('(max-width: 640px)');
