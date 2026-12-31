declare global {
	namespace App {
		interface PageState {
			/** Whether what was found in a pasted list is shown, over the box it was pasted in. */
			listRead?: boolean;
		}
	}
}

export {};
