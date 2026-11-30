import { browserTest as test, expect, roleNavigation, uiAction, uiMutation } from './support.mjs';
test('@REQ-001 user controls and real frontend mutation', async ({page}, info) => {
  await page.goto('/?role=USER' + (process.env.FUNCTIONAL_FAILURE === 'readonly' ? '&readonly=1' : ''));
  await roleNavigation(page, info, 'USER', ['nav-USER','nav-account'], ['nav-ADMIN']);
  if (process.env.FUNCTIONAL_FAILURE === 'heading') {
    await uiAction(page, info, 'REQ-001', 'CREATE', 'heading');
    return;
  }
  await uiAction(page, info, 'REQ-001', 'UPDATE', 'edit');
  await uiAction(page, info, 'REQ-001', 'DELETE', 'delete');
  await uiMutation(page, info, 'REQ-001', 'CREATE', 'create', 'POST', '/api/items');
  await expect(page.getByTestId('result')).toHaveText('browser');
});
test('@REQ-001 administrator navigation excludes personal workflow', async ({page}, info) => {
  await page.goto('/?role=ADMIN' + (process.env.FUNCTIONAL_FAILURE === 'role-leak' ? '&leak=1' : ''));
  await roleNavigation(page, info, 'ADMIN', ['nav-ADMIN','nav-account'], ['nav-USER']);
});
