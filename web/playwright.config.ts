import { defineConfig } from '@playwright/test';

import { LEARNERS } from './tests/learners';

// Node's environment, declared here rather than through a dependency for one variable.
declare const process: { env: Record<string, string | undefined> };

// Each learner's server holds the whole pack, about 3 GB; WALKERS names the learners a run
// needs where memory holds fewer than all, such as `WALKERS=second-day,three-months`.
const walkers = process.env['WALKERS']?.split(',');
const started = Object.entries(LEARNERS).filter(([learner]) => walkers?.includes(learner) ?? true);

// A browser the computer has, such as `BROWSER_CHANNEL=msedge` on Windows, where Playwright's own
// can't be installed.
const channel = process.env['BROWSER_CHANNEL'];

// Simulating three months and loading the real pack take a minute or two.
const SERVER_START = 300_000;

export default defineConfig({
	testDir: 'tests',
	outputDir: 'test-results',
	timeout: 600_000,
	workers: 1,
	use: {
		browserName: 'chromium',
		...(channel === undefined ? {} : { channel }),
		trace: 'off',
		// Scrollbars take their place at desktop width, as they do on Windows.
		launchOptions: { ignoreDefaultArgs: ['--hide-scrollbars'] }
	},
	webServer: started.map(([learner, port]) => ({
		command: `cd ../server && uv run python -m tests.dev ${learner} ${port} --localhost`,
		url: `http://127.0.0.1:${port}/sign-in`,
		timeout: SERVER_START,
		reuseExistingServer: false
	}))
});
