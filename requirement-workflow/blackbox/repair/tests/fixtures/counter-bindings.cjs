const count = {css: '#count'};
const increase = {role: 'button', name: 'Increase', control: {role: 'button', name: 'Increase'}};
const read = {path: '/counter'};
module.exports = {
  backend: {'ACC-API': async c => {
    await c.observe(read, r => c.equal(r.body.count, 0));
    await c.action('increase', {method: 'POST', path: '/counter'}, {
      expect: r => c.equal(r.body.count, 1),
      readback: {request: read, expect: r => c.equal(r.body.count, 1)}
    });
  }},
  browser: {'ACC-UI': async c => {
    await c.goto('/');
    await c.expectText(count, '0');
    await c.click(increase);
    await c.expectText(count, '1');
    await c.reload();
    await c.expectText(count, '1');
  }},
  reset: async c => { const r = await c.http({method: 'POST', path: '/reset'}); c.equal(r.status, 200); },
  cleanState: async c => { await c.observe(read, r => c.equal(r.body.count, 0)); },
  bootstrap: async c => { await c.observe(read, r => c.equal(r.body.count, 0)); },
  visual: {counter: async c => { await c.goto('/'); await c.text(count); }},
  validate: {counter: async c => { await c.goto('/'); await c.validateControl(increase); }}
};
