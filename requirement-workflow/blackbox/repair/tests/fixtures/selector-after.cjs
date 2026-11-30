async function workflow(c) {
  await c.hookContext('ACC-001', async c => {
    await c.goto('/page');
    c.equal(await c.text(c.hook('ACC-001', 'observable', 'actor')), 'Staff');
  });
  await c.fill(c.hook('ACC-001', 'field', 'value'), 'hello');
  await c.click(c.hook('ACC-001'));
  await c.expectText(c.hook('ACC-001', 'observable', 'count'), '1');
}
