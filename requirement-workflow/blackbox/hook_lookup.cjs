'use strict';
const {performance} = require('node:perf_hooks');
// Host-owned lookup on the real page. No selector discovery or synthetic DOM.
const fail = (owner, message) => { const error = new Error(message); error.owner = owner; throw error; };
const bad = message => fail('ACCEPTANCE_BINDING', message);
function descriptor(contract, declarations, id, kind = 'action', key = 'primary', recordKey) {
  const row = declarations?.surfaces.find(s => s.obligationId === id && s.kind === kind && s.key === key);
  if (!row) bad('Undeclared hook surface: ' + id + '/' + kind + '/' + key);
  const value = {hook: row.hookId, obligationId: id};
  if (recordKey !== undefined) value.recordKey = String(recordKey);
  return value;
}
function selector(id) {
  return `[data-testid="${id}"], [data-acceptance-hooks~="${id}"]`;
}
async function lookup(page, binding, contract, declarations, contexts, purpose) {
  if (!binding || Object.keys(binding).some(k => !['hook', 'obligationId', 'recordKey'].includes(k))) bad('Hook bindings cannot substitute selectors or fallbacks.');
  const row = declarations?.surfaces.find(s => s.hookId === binding.hook && s.obligationId === binding.obligationId);
  if (!row) bad('Binding hook differs from the declared generation contract.');
  const root = contract.hooks.find(s => s.obligationId === row.obligationId);
  const pathname = new URL(page.url()).pathname;
  if (!(pathname === row.pathPrefix || pathname.startsWith(row.pathPrefix.endsWith('/') ? row.pathPrefix : row.pathPrefix + '/'))) bad('Hook used outside declared page context.');
  if (!contexts.has(row.obligationId)) bad('Hook requires verified actor/page context.');
  if (row.repeated !== ('recordKey' in binding)) bad('Repeated hooks require stable record identity; single hooks cannot be row-scoped.');
  if (row.repeated && (typeof binding.recordKey !== 'string' || !binding.recordKey)) bad('Missing runtime record identity.');
  const scope = row.repeated ? selector(root.hookId + '--row--' + Buffer.from(binding.recordKey).toString('hex')) : null;
  const css = selector(row.hookId);
  const deadline = performance.now() + 3000;
  let locator;
  try {
    locator = scope ? page.locator(scope).locator(css) : page.locator(css);
    let reason, owner;
    // Presence and cardinality are one bounded observation. A render may detach
    // the exact hook between awaits; only duplicates fail immediately.
    do {
      const direct = await page.evaluate(({css, scope}) => {
        const parents = scope ? [...document.querySelectorAll(scope)] : [document];
        return {parents: parents.length, count: parents.reduce((n, p) => n + p.querySelectorAll(css).length, 0)};
      }, {css, scope});
      if (direct.parents > 1 || direct.count > 1) fail('CUSTOMER_CODE', 'Required hook cardinality is not one: ' + row.hookId);
      const count = await locator.count();
      if (count > 1) fail('CUSTOMER_CODE', 'Required hook cardinality is not one: ' + row.hookId);
      owner = direct.count !== count ? 'FRAMEWORK' : 'CUSTOMER_CODE';
      reason = 'Required hook cardinality is not one: ' + row.hookId;
      if (owner === 'FRAMEWORK') reason = 'Hook locator disagrees with exact served DOM identity after readiness wait.';
      if (direct.parents === 1 && direct.count === 1 && count === 1) {
        // Conditional observables need identity at readiness, visibility only
        // after their business trigger. Neither path replays an action.
        if (purpose === 'witness' && row.kind === 'observable') return locator;
        reason = 'Required hook is hidden.';
        if (await locator.isVisible()) {
          if (row.kind === 'observable') return locator;
          reason = 'Required hook is disabled.';
          if (await locator.isEnabled()) {
            reason = 'Required field hook is not editable.';
            if (purpose !== 'fill' || await locator.isEditable()) {
              const aria = await locator.ariaSnapshot();
              reason = 'Interactive hook requires an accessible role and name.';
              if (/^- (?:button|link|textbox|searchbox|combobox|checkbox|radio|spinbutton|slider|switch|menuitem|menuitemcheckbox|menuitemradio|tab|option|treeitem) "[^"\n]+"/m.test(aria)) {
                if (purpose === 'click' || (purpose === 'validate' && row.kind === 'action')) {
                  try { await locator.click({trial: true}); }
                  catch (error) { fail('CUSTOMER_CODE', 'Required hook is not interactable: ' + error.message); }
                }
                return locator;
              }
            }
          }
        }
      }
      if (performance.now() >= deadline) break;
      await new Promise(resolve => setTimeout(resolve, 50));
    } while (true);
    if (owner !== 'FRAMEWORK' && purpose === 'witness' && row.kind === 'observable') {
      bad('Observable hook is absent in this readiness state; trigger its condition before witnessing it.');
    }
    fail(owner, reason);
  } catch (error) { if (error.owner) throw error; fail('FRAMEWORK', 'Deterministic hook lookup failed: ' + error.message); }
}
module.exports = {descriptor, lookup};
