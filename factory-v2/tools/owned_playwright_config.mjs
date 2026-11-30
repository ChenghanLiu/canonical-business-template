// Preserve ordinary smoke config, but never let it select another browser runtime.
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import config from './smoke/playwright.config.mjs';

const smoke = path.join(path.dirname(fileURLToPath(import.meta.url)), 'smoke');
function testDirectory(value = '.') {
  const directory = path.resolve(smoke, value);
  const relative = path.relative(smoke, directory);
  if (relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative))
    throw new Error('FACTORY_BROWSER_CONFIGURATION: testDir must remain inside the isolated smoke tree');
  return directory;
}
function owned(use = {}) {
  if ((use.browserName && use.browserName !== 'chromium') || use.channel || use.connectOptions ||
      use.launchOptions?.executablePath || use.launchOptions?.channel)
    throw new Error('FACTORY_BROWSER_CONFIGURATION: smoke must use Factory Chromium, not a custom executable/channel/connection');
}
owned(config.use);
for (const project of config.projects || []) owned(project.use);
export default {
  ...config,
  testDir: testDirectory(config.testDir),
  ...(config.projects ? { projects: config.projects.map(project => ({ ...project,
    ...(project.testDir ? { testDir: testDirectory(project.testDir) } : {}) })) } : {})
};
