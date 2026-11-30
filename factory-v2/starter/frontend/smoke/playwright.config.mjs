import { defineConfig } from 'playwright/test';
export default defineConfig({
  testDir: '.', workers: 1, retries: 0, forbidOnly: true, timeout: 20000,
  reporter: [['json', { outputFile: process.env.SMOKE_REPORT || 'smoke-report.json' }]],
  outputDir: process.env.SMOKE_OUTPUT || 'test-results',
  use: { baseURL: process.env.FRONTEND_URL, trace: 'retain-on-failure', screenshot: 'only-on-failure',
    headless: true, viewport: { width: 1440, height: 900 } },
  projects: [
    { name: 'api', testMatch: '**/*.api.spec.mjs' },
    { name: 'browser', testMatch: '**/*.browser.spec.mjs' }
  ]
});
