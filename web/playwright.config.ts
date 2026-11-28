import { defineConfig } from '@playwright/test';

import { LEARNERS } from './tests/learners';

// Simulating three months and loading the real pack take a minute or two.
const SERVER_START = 300_000;

export default defineConfig({
	testDir: 'tests',
	outputDir: 'test-results',
	timeout: 600_000,
	workers: 1,
	use: { browserName: 'chromium', trace: 'off' },
	webServer: Object.entries(LEARNERS).map(([learner, port]) => ({
		command: `cd ../server && uv run python -m tests.dev ${learner} ${port}`,
		url: `http://127.0.0.1:${port}/sign-in`,
		timeout: SERVER_START,
		reuseExistingServer: false
	}))
});
