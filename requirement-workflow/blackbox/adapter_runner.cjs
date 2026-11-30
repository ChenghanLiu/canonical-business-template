'use strict';
// Fixed host executor. Customer callbacks receive capabilities, not sessions,
// browser handles, filesystem access, process launch or result constructors.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const readline = require('node:readline');
const {isDeepStrictEqual} = require('node:util');
const {randomUUID} = require('node:crypto');
const {performance} = require('node:perf_hooks');
const hookLookup = require('./hook_lookup.cjs');
const {EvidenceResolver, validate: validateEvidence, unavailable, PRODUCERS} = require('./evidence_resolver.cjs');
const lines = readline.createInterface({input: process.stdin});
const incoming = lines[Symbol.asyncIterator]();
let activeBrowser;
process.on('SIGTERM', async () => {
  try { if (activeBrowser) await activeBrowser.close(); }
  finally { process.exit(143); }
});
const send = value => process.stdout.write(JSON.stringify(value) + '\n');
const normalize = value => value === undefined ? null : JSON.parse(JSON.stringify(value));
const redact = value => Array.isArray(value) ? value.map(redact) : value && typeof value === 'object' ?
  Object.fromEntries(Object.entries(value).map(([k, v]) => [k, /^(password|token|access_token|cookie|set-cookie|authorization|secret|api_key)$/i.test(k) ? '[REDACTED]' : redact(v)])) : value;
class Fault extends Error {
  constructor(message, owner) { super(message); this.owner = owner; }
}
function playwright() {
  try { return require('playwright'); }
  catch (error) { throw new Fault('Host Playwright dependency unavailable: ' + error.message, 'ENVIRONMENT'); }
}
const adapter = message => { throw new Fault(message, 'ACCEPTANCE_ADAPTER'); };
const customer = message => { throw new Fault(message, 'CUSTOMER_CODE'); };
const assertBinding = (ok, message) => { if (!ok) adapter(message); };
const viewports = [{name: 'desktop', width: 1440, height: 900}, {name: 'medium', width: 1024, height: 768}, {name: 'mobile', width: 390, height: 844}];

async function main(input) {
  const source = fs.readFileSync(input.module, 'utf8');
  function loadBindings() {
    const exports = {exports: {}};
    // Ordinary JS functions, not a workflow interpreter or generated test harness.
    vm.runInNewContext(source, {module: exports}, {filename: input.module, timeout: 2000});
    return exports.exports;
  }
  const bindings = loadBindings();
  assertBinding(bindings && typeof bindings === 'object', 'Binding module must export an object.');
  let runtime = input.context;
  let browser;
  const mode = input.mode;
  const hookContract = input.hookContract;
  const hookDeclarations = input.hookDeclarations;
  const witnessedHooks = new Set();
  const evidenceFailures = new Map();
  const scopeListeners = new Set();
  let bootstrapEvidence;
  const ownerFor = owner => owner === 'ACCEPTANCE_ADAPTER' && ['browser', 'visual', 'validate'].includes(mode) ? 'BROWSER_ADAPTER' : owner;
  const failed = error => ({status: error.owner === 'CUSTOMER_CODE' ? 'FAIL' : 'BLOCKED', failureOwner: ownerFor(error.owner || 'ACCEPTANCE_ADAPTER'), actualResult: error.message,
    ...(error.evidenceFailure ? {evidenceFailure: error.evidenceFailure} : {})});
  const save = (name, value) => {
    const dest = path.join(input.output, name + '.json');
    fs.writeFileSync(dest, JSON.stringify(redact(value), null, 2) + '\n');
    return dest;
  };
  async function control(operation, data) {
    send({type: 'control', operation, ...data});
    const reply = JSON.parse((await incoming.next()).value);
    const previousScope = runtime.evidenceScopeId;
    runtime = reply.error ? (reply.context || runtime) : reply.value.context;
    if (previousScope !== runtime.evidenceScopeId) {
      bootstrapEvidence = undefined;
      for (const invalidate of scopeListeners) await invalidate();
    }
    if (reply.error) throw new Fault(reply.error, reply.owner);
    return reply.value.receipt;
  }
  async function ensureBootstrap() {
    if (!bootstrapEvidence && !runtime.evidenceReceipts?.bootstrap && !runtime.acceptanceStarted && runtime.ownedRuntime && typeof bindings.bootstrap === 'function') {
      bootstrapEvidence = (await runCase('bootstrap', b => b.bootstrap, undefined, true)).result;
      if (bootstrapEvidence.status === 'PASS') await control('bootstrapEvidence', {receipt: bootstrapEvidence});
    }
  }
  async function isolatedCase(id, select, viewport, consumer = id) {
    if (typeof select(bindings) !== 'function') return runCase(id, select, viewport, false, consumer);
    let baseline, failure;
    try {
      baseline = await control('caseBoundary', {caseId: id});
      if (!baseline || !['PASS', 'CALLER_SUPPLIED'].includes(baseline.status)) {
        throw new Fault('Host did not establish the case baseline.', 'FRAMEWORK');
      }
      const needs = Object.values(bindings.evidence?.consumers?.[consumer] || {});
      if (needs.some(need => need.required !== false && need.anyOf.some(key => {
        const spec = bindings.evidence?.capabilities?.[key];
        return spec?.producer === 'LIFECYCLE' && spec.operation === 'bootstrap';
      }))) await ensureBootstrap();
    } catch (error) { failure = error; }
    const value = await runCase(id, failure ? () => async () => { throw failure; } : select, viewport, false, consumer);
    value.result.caseBaseline = baseline || {status: 'BLOCKED', reason: failure.message};
    return value;
  }
  function url(layer, route) {
    assertBinding(typeof route === 'string' && route.startsWith('/') && !route.startsWith('//'), 'Request/navigation binding must be a local absolute path.');
    const base = runtime.urls[layer];
    const value = new URL(route, base);
    assertBinding(value.origin === new URL(base).origin, 'Binding cannot override authoritative runtime URL.');
    return value.href;
  }
  async function launch() {
    if (!browser) {
      try { browser = await playwright().chromium.launch({headless: true}); activeBrowser = browser; }
      catch (error) { throw new Fault('Host Chromium unavailable: ' + error.message, 'ENVIRONMENT'); }
    }
    return browser;
  }

  async function runCase(id, select, viewport, readonlyBootstrap = false, consumer = id) {
    const caseBindings = loadBindings();
    const fn = select(caseBindings);
    const http = [], reads = [], effects = [], assertions = [], actions = [], loads = [], network = [], consoleEvents = [], pageErrors = [];
    const steps = new Map(), sessions = new Map(), revoked = new Map(), disposables = [];
    const actionResponses = new Map();
    const observations = [], claims = [], contexts = [], diagnostics = [];
    const responses = new WeakMap();
    let correlation, purpose, preconditionDepth = 0, hookSetupDepth = 0;
    const contextStamp = () => ({runtimeIdentity: runtime.identity, scopeId: runtime.evidenceScopeId || runtime.identity});
    let touchedScope;
    async function touchRuntime() {
      const scope = runtime.evidenceScopeId || runtime.identity;
      if (touchedScope !== scope) {
        await control('caseTouched', {acceptance: !readonlyBootstrap});
        touchedScope = scope;
      }
    }
    function record(kind, value) {
      const context = contextStamp();
      if (!contexts.some(c => isDeepStrictEqual(c, context))) contexts.push(context);
      const row = {id: randomUUID(), kind, context, ...normalize(value),
        ...(kind === 'BROWSER' && browserSession ? {sessionId: browserSession.info.id, principal: normalize(browserSession.info.principal)} : {})};
      observations.push(row);
      correlation = [row.id];
      return row;
    }
    async function asserted(ids, fn, label = 'BUSINESS') {
      const previous = correlation, previousPurpose = purpose, start = assertions.length;
      correlation = ids; purpose = label;
      try { await fn(); }
      finally { correlation = previous; purpose = previousPurpose; }
      assertBinding(assertions.length > start, 'Observation callback must assert its frozen predicate.');
      return assertions.slice(start).map(a => a.id);
    }
    contexts.push(contextStamp());
    let page, browserContext, browserSession, observed = 0;
    const uiProof = {};
    const hookContexts = new Set();
    const exercisedHooks = new Set();
    const shotRefs = [], pageMeasurements = [];
    const caseId = id.replace(/[^A-Za-z0-9_-]/g, '_');
    const invalidate = async () => {
      steps.clear(); actionResponses.clear(); sessions.clear(); revoked.clear(); hookContexts.clear();
      if (browserContext) await browserContext.close();
      browserContext = undefined; page = undefined; browserSession = undefined; correlation = undefined;
    };
    scopeListeners.add(invalidate);
    async function transport(client, binding, headers = {}, authentication = false, sessionInfo = {}) {
      assertBinding(binding && typeof binding === 'object' && typeof binding.path === 'string', 'Malformed HTTP binding.');
      const method = binding.method || 'GET';
      assertBinding(['GET', 'HEAD', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'].includes(method), 'Malformed HTTP method.');
      assertBinding(!readonlyBootstrap || authentication || ['GET', 'HEAD', 'OPTIONS'].includes(method), 'Initial bootstrap evidence cannot create or mutate business fixtures.');
      const target = url('backend', binding.path);
      const credentialFree = sessionInfo.principal?.kind === 'ANONYMOUS';
      if (credentialFree) {
        assertBinding(!authentication && !Object.keys(headers).length && !Object.keys(binding.headers || {}).length
          && !(await client.storageState()).cookies.length, 'Anonymous target requires a fresh credential-free transport.');
      }
      let response, text;
      await touchRuntime();
      try {
        response = await client.fetch(target, {method, data: binding.body, headers: {...headers, ...binding.headers}, timeout: Math.min(input.timeout, 15000), maxRedirects: 0});
        text = await response.text();
      } catch (error) {
        // A partial exchange proves neither a business outcome nor its cause.
        // In particular, an uncertain mutation must not be replayed.
        record('HTTP_TRANSPORT_FAILURE', {method, path: binding.path, url: target,
          authentication, sessionId: sessionInfo.id, principal: sessionInfo.principal,
          error: error.message});
        throw new Fault('HTTP transport evidence unavailable; customer ownership unproven: ' + error.message, 'ENVIRONMENT');
      }
      let body;
      try { body = JSON.parse(text); } catch { body = text; }
      const result = {status: response.status(), body, headers: response.headers()};
      const row = record('HTTP', {method, path: binding.path, url: target, status: result.status, requestBody: binding.body, responseBody: body,
        authentication, sessionId: sessionInfo.id, principal: sessionInfo.principal, ...(credentialFree ? {credentialFree: true} : {})});
      http.push(row);
      observed++;
      const value = normalize(result);
      responses.set(value, row);
      return value;
    }
    async function newSession(actor) {
      const client = await playwright().request.newContext();
      disposables.push(client);
      let headers = {};
      const info = {id: randomUUID()};
      if (actor) {
        const login = caseBindings.roles?.[actor];
        assertBinding(typeof login === 'function', 'Unknown actor/login binding: ' + actor);
        headers = await login(Object.freeze({request: b => transport(client, b, {}, true, info), equal, check,
          identify: async (response, spec) => {
            const row = responses.get(response);
            assertBinding(row?.authentication && row.sessionId === info.id, 'Principal identity must come from this authenticated session.');
            const pointer = p => {
              assertBinding(typeof p === 'string' && p.startsWith('/'), 'Identity requires explicit response JSON pointers.');
              return p.slice(1).split('/').reduce((value, key) => value?.[key.replace(/~1/g, '/').replace(/~0/g, '~')], response);
            };
            assertBinding(spec && spec.subject !== undefined && spec.role !== undefined, 'Frozen intended subject and role are required.');
            assertBinding(spec.actor === undefined || (typeof spec.actor === 'string' && spec.actor.length > 0), 'Semantic actor must be the explicit frozen participant label.');
            const subject = pointer(spec.subjectPointer), role = pointer(spec.rolePointer);
            const proof = await asserted([row.id], () => {
              check(row.status >= 200 && row.status < 300, 'Authenticated identity request succeeds');
              equal(subject, spec.subject, 'Authenticated subject matches intended principal');
              equal(role, spec.role, 'Authenticated role matches intended role');
            }, 'IDENTITY');
            info.principal = {actor: spec.actor || actor, bindingActor: actor, subject, role, sessionId: info.id, observationId: row.id, assertions: proof};
          }})) || {};
        assertBinding(typeof headers === 'object' && !Array.isArray(headers), 'Login mapping must return headers or nothing.');
      }
      return {client, headers, info};
    }
    async function session(actor, fresh = false) {
      if (fresh) return newSession(actor);
      if (!sessions.has(actor)) sessions.set(actor, await newSession(actor));
      return sessions.get(actor);
    }
    async function call(binding, fresh = false) {
      assertBinding(binding && typeof binding === 'object', 'Malformed request binding.');
      const s = await session(binding.actor, fresh);
      return transport(s.client, binding, s.headers, false, s.info);
    }
    function check(ok, message = 'Frozen customer assertion') {
      assertBinding(typeof ok === 'boolean', 'Assertion must evaluate to a boolean.');
      assertBinding(observed > 0, 'Assertion requires a real observation.');
      assertions.push({id: randomUUID(), message, passed: ok, purpose: preconditionDepth ? 'PRECONDITION' : purpose || 'BUSINESS',
        observationIds: correlation || observations.slice(-1).map(o => o.id)});
      if (!ok) {
        if (preconditionDepth) adapter('Unproven collection/context precondition: ' + message);
        customer(message);
      }
    }
    function equal(actual, expected, message = 'Observed value equals frozen expectation') {
      check(isDeepStrictEqual(normalize(actual), normalize(expected)), message + ': expected ' + JSON.stringify(expected) + ', observed ' + JSON.stringify(actual));
    }
    async function precondition(verify) {
      assertBinding(typeof verify === 'function', 'Precondition requires an observation callback.');
      const start = observed, checked = assertions.length;
      preconditionDepth++;
      try { await verify(ctx); }
      catch (error) {
        if (error instanceof Fault && error.owner === 'CUSTOMER_CODE') {
          adapter('Unproven collection/context precondition: ' + error.message);
        }
        throw error;
      }
      finally { preconditionDepth--; }
      assertBinding(observed > start && assertions.length > checked, 'Precondition needs fresh observations and assertions.');
    }
    async function observe(binding, expect, sideEffect = false) {
      assertBinding(typeof expect === 'function', 'Readback requires a business assertion callback.');
      const value = await call(binding, true);
      const record = {sourceInteraction: http[http.length - 1].id, response: normalize(value)};
      reads.push(record);
      if (sideEffect) effects.push(record);
      const proof = await asserted([record.sourceInteraction], () => expect(value));
      claims.push({kind: sideEffect ? 'SIDE_EFFECT' : 'READ_BACK', observations: [record.sourceInteraction], assertions: proof});
      return value;
    }
    async function action(key, binding, options = {}) {
      assertBinding(typeof key === 'string' && key.length && !steps.has(key), 'Repeated or invalid action key; completed transitions are never replayed.');
      steps.set(key, 'STARTED');
      const value = await call(binding);
      actions.push({name: key, method: binding.method || 'GET', path: binding.path});
      if (options.expect) {
        const proof = await asserted([responses.get(value).id], () => options.expect(value));
        if (options.rejection === true) claims.push({kind: 'REJECTION', target: responses.get(value).id, assertions: proof});
      }
      for (const b of [options.readback, ...(options.sideEffects || [])].filter(Boolean)) {
        await observe(b.request, b.expect, b !== options.readback);
      }
      steps.set(key, 'COMPLETE');
      actionResponses.set(key, normalize(value));
      return value;
    }
    async function readPair(binding) {
      const value = await call(binding.request || binding, true);
      check(value.status >= 200 && value.status < 300, 'Invariant observation is reachable');
      return {id: responses.get(value).id, value: normalize(binding.project ? binding.project(value) : value.body)};
    }
    async function comparePairs(bindings, before) {
      const pairs = [];
      for (let i = 0; i < bindings.length; i++) {
        const after = await readPair(bindings[i]);
        const proof = await asserted([before[i].id, after.id], () => equal(after.value, before[i].value, 'Observed state remains unchanged'));
        pairs.push({before: before[i].id, after: after.id, assertions: proof});
      }
      return pairs;
    }
    async function authorize(binding, options) {
      assertBinding(options && ['ALLOW', 'DENY'].includes(options.decision) && typeof options.expect === 'function', 'Authorization requires a target decision and frozen target assertion.');
      assertBinding(options.unauthenticated === undefined || typeof options.unauthenticated === 'boolean', 'Anonymous mode must be a boolean.');
      assertBinding(!options.unauthenticated || (options.decision === 'DENY' && !binding.actor && !options.afterLogout
        && !Object.keys(binding.headers || {}).length), 'Anonymous denial cannot supply an actor, credentials, or an ALLOW decision.');
      const unchanged = options.unchanged || [], before = [];
      for (const read of unchanged) before.push(await readPair(read));
      let witnessValue, witness;
      if (options.targetWitness) {
        const spec = options.targetWitness;
        assertBinding(spec.request && ['GET', 'HEAD', 'OPTIONS'].includes(spec.request.method || 'GET')
          && typeof spec.expect === 'function', 'Target witness requires a read-only request and frozen correlation assertion.');
        witnessValue = await call(spec.request, true);
        witness = responses.get(witnessValue);
        assertBinding(witness.principal?.subject != null && witness.status >= 200 && witness.status < 300,
          'Intended target existence is not established by an authenticated successful witness.');
      }
      assertBinding(!options.afterLogout || revoked.has(binding.actor), 'Revoked-session authorization requires a completed logout.');
      const old = options.afterLogout && revoked.get(binding.actor);
      let anonymous;
      if (options.unauthenticated) {
        const actor = input.plan.acceptanceObligations.find(o => o.obligationId === id)?.actor;
        assertBinding(typeof actor === 'string' && actor.length > 0, 'Anonymous denial requires the frozen participant label.');
        anonymous = await newSession();
        anonymous.info.principal = {kind: 'ANONYMOUS', actor, sessionId: anonymous.info.id};
      }
      const intended = old || anonymous;
      const value = intended ? await transport(intended.client, binding, intended.headers, false, intended.info) : await call(binding);
      const target = responses.get(value);
      if (options.decision === 'DENY' && value.status === 404) {
        assertBinding(witness, 'Concealed-target denial requires an explicit target-existence witness.');
      }
      if (options.decision === 'DENY' && value.status >= 400 && value.status < 500
          && ![401, 403, 404].includes(value.status)) {
        // A rejected operation is not a proven permission decision or an access grant.
        await comparePairs(unchanged, before);
        assertBinding(false, `HTTP ${value.status} does not establish the intended permission decision. `
          + 'Map input/state rejection separately and retain independent authorization proof.');
      }
      await asserted([target.id], () => {
        check(options.decision === 'ALLOW' ? value.status >= 200 && value.status < 300 : [401, 403, 404].includes(value.status), 'Intended target authorization decision');
      }, 'HOST_DECISION');
      const proof = await asserted([target.id], () => options.expect(value));
      const targetWitness = witness ? {observation: witness.id,
        assertions: await asserted([witness.id, target.id], () => options.targetWitness.expect(witnessValue, value), 'TARGET_WITNESS')} : undefined;
      const disclosureAssertions = options.noDisclosure ? await asserted([target.id], () => options.noDisclosure(value)) : [];
      const pairs = await comparePairs(unchanged, before);
      if (options.ui) {
        if (browserContext) await browserContext.close();
        page = undefined; browserContext = undefined;
        browserSession = intended || await session(binding.actor);
      }
      const start = observations.length, checked = assertions.length;
      if (options.ui) await options.ui();
      const uiAssertions = assertions.slice(checked).map(a => a.id);
      claims.push({kind: 'AUTHORIZATION', decision: options.decision, target: target.id, assertions: proof,
        disclosureAssertions, pairs, targetWitness, uiObservations: observations.slice(start).filter(o => o.kind === 'BROWSER'
          && assertions.slice(checked).some(a => a.observationIds.includes(o.id))).map(o => o.id), uiAssertions});
      return value;
    }
    async function preserve(bindings, operation) {
      assertBinding(Array.isArray(bindings) && bindings.length && typeof operation === 'function', 'Preservation requires before/after readers and an operation.');
      const before = [];
      for (const binding of bindings) before.push(await readPair(binding));
      const start = observations.length;
      await operation();
      const operations = observations.slice(start).map(o => o.id);
      assertBinding(operations.length > 0, 'Preservation requires a real observed operation.');
      const pairs = await comparePairs(bindings, before);
      claims.push({kind: 'PRESERVATION', operations, pairs, assertions: pairs.flatMap(p => p.assertions)});
    }
    async function ensurePage() {
      assertBinding(!readonlyBootstrap, 'Initial bootstrap evidence uses read-only API observations, not browser side effects.');
      if (!page) {
        browserContext = await (await launch()).newContext({viewport: viewport || viewports[0],
          ...(browserSession ? {storageState: await browserSession.client.storageState()} : {})});
        if (browserSession) {
          const origins = Object.values(runtime.urls).map(value => new URL(value).origin);
          await browserContext.route('**/*', route => route.continue({headers: {
            ...route.request().headers(), ...(origins.includes(new URL(route.request().url()).origin) ? browserSession.headers : {})}}));
        }
        page = await browserContext.newPage();
        page.setDefaultTimeout(Math.min(input.timeout, 5000));
        page.on('response', r => network.push({url: r.url(), method: r.request().method(), status: r.status(), resourceType: r.request().resourceType()}));
        page.on('requestfailed', r => network.push({url: r.url(), resourceType: r.resourceType(), failed: true, error: r.failure()?.errorText}));
        page.on('console', m => consoleEvents.push({type: m.type(), text: m.text(), location: m.location()}));
        page.on('pageerror', e => pageErrors.push(e.message));
      }
      return page;
    }
    function locate(binding) {
      assertBinding(binding && typeof binding === 'object', 'Malformed selector binding.');
      const keys = ['text', 'label', 'role', 'testId', 'css'].filter(k => k in binding);
      assertBinding(keys.length === 1 && typeof binding[keys[0]] === 'string' && binding[keys[0]].length, 'Selector requires exactly one explicit strategy.');
      if (keys[0] === 'text') return page.getByText(binding.text, {exact: true});
      if (keys[0] === 'label') return page.getByLabel(binding.label, {exact: true});
      if (keys[0] === 'role') {
        assertBinding(typeof binding.name === 'string', 'Role selector requires an exact accessible name.');
        return page.getByRole(binding.role, {name: binding.name, exact: true});
      }
      if (keys[0] === 'testId') return page.getByTestId(binding.testId);
      return page.locator(binding.css);
    }
    async function target(binding, purpose) {
      await ensurePage();
      if (binding?.hook !== undefined) {
        const row = hookDeclarations?.surfaces.find(s => s.hookId === binding.hook && s.obligationId === binding.obligationId);
        if (row) witnessedHooks.add(row.hookId);
        observed++;
        return hookLookup.lookup(page, binding, hookContract, hookDeclarations, hookContexts, purpose);
      }
      const covered = mode === 'browser' && hookContract?.hooks.some(h => h.obligationId === id);
      const setupControl = covered && purpose !== undefined && hookSetupDepth > 0 && binding.control;
      if (covered && purpose !== undefined && !setupControl) {
        throw new Fault('Hook-covered workflow cannot substitute inferred text/CSS selectors.', 'ACCEPTANCE_BINDING');
      }
      let locator;
      try {
        locator = locate(binding);
        const candidates = [locator, ...(binding.fallback || []).map(locate)];
        // SPA navigation can finish before its data-backed controls are attached.
        // Retry observation only; never replay the business action or relax identity.
        const deadline = performance.now() + Math.min(input.timeout, 5000);
        do {
          for (const candidate of candidates) {
            const count = await candidate.count();
            assertBinding(count <= 1, 'Ambiguous selector binding.');
            if (count === 1) {
              if (covered) {
                const identities = await candidate.evaluate((node, includeRelated) => {
                  const nodes = [node];
                  if (includeRelated) {
                    nodes.push(...node.querySelectorAll('[data-testid],[data-acceptance-hooks]'));
                    for (let parent = node.parentElement; parent; parent = parent.parentElement) nodes.push(parent);
                  }
                  return nodes.flatMap(element => [element.getAttribute('data-testid'),
                    ...(element.getAttribute('data-acceptance-hooks') || '').split(/\s+/)]);
                }, Boolean(setupControl));
                if (hookDeclarations?.surfaces.some(row => identities.includes(row.hookId))) {
                  throw new Fault('Declared observable hooks cannot be read through substitute selectors.', 'ACCEPTANCE_BINDING');
                }
              }
              if (setupControl) {
                const witness = locate(binding.control);
                assertBinding(await witness.count() === 1, 'Setup requires one independent source-backed control witness.');
                const handle = await witness.elementHandle();
                try {
                  assertBinding(handle && await candidate.evaluate((node, control) => node === control, handle),
                    'Setup selector and independent control witness disagree.');
                } finally { if (handle) await handle.dispose(); }
              }
              return candidate;
            }
          }
          if (performance.now() >= deadline) break;
          await new Promise(resolve => setTimeout(resolve, 50));
        } while (true);
        if (binding.control) {
          const witness = locate(binding.control);
          if (await witness.count() && await witness.first().isVisible()) adapter('Required control exists but implementation selector is wrong.');
          observed++;
          customer('Required control is absent from the served UI.');
        }
        adapter('Selector target missing without an independent required-control witness.');
      } catch (error) {
        if (error instanceof Fault) throw error;
        if (page.isClosed()) throw new Fault('Host page closed during selector resolution.', 'FRAMEWORK');
        adapter('Invalid selector binding: ' + error.message);
      }
    }
    async function uiAction(name, binding, value) {
      const loc = await target(binding, name);
      actions.push({name, binding: normalize(binding)});
      try {
        if (name === 'click') await loc.click();
        if (name === 'fill') await loc.fill(String(value));
        if (name === 'select') await loc.selectOption(value);
        observed++;
        record('BROWSER', {operation: name, binding: normalize(binding)});
        if (binding?.hook) exercisedHooks.add(binding.hook);
      } catch (error) { customer('Required UI action failed: ' + error.message); }
    }
    async function text(binding) {
      const loc = await target(binding);
      const value = await loc.innerText();
      observed++;
      reads.push({binding: normalize(binding), text: value});
      record('BROWSER', {operation: 'text', binding: normalize(binding), value});
      return value;
    }
    async function expectText(binding, expected, options = {}) {
      assertBinding(typeof expected === 'string' && options && typeof options === 'object'
        && Object.keys(options).every(key => ['match', 'timeoutMs'].includes(key))
        && ['exact', 'contains'].includes(options.match || 'exact'), 'Invalid bounded text expectation.');
      const timeout = options.timeoutMs ?? Math.min(input.timeout, 5000);
      assertBinding(Number.isInteger(timeout) && timeout > 0 && timeout <= Math.min(input.timeout, 5000),
        'Text observation timeout exceeds the host bound.');
      assertBinding(options.match !== 'contains' || expected.length > 0, 'Contains expectation cannot be empty.');
      const loc = await target(binding);
      let actual = '';
      const matches = value => options.match === 'contains' ? value.includes(expected) : value === expected;
      const deadline = performance.now() + timeout;
      do {
        actual = await loc.innerText();
        if (matches(actual)) break;
        await new Promise(resolve => setTimeout(resolve, 50));
      } while (performance.now() < deadline);
      observed++;
      reads.push({binding: normalize(binding), text: actual});
      record('BROWSER', {operation: 'expectText', binding: normalize(binding), value: actual,
        expectation: {match: options.match || 'exact', expected, timeoutMs: timeout}});
      if (options.match === 'contains') check(matches(actual), 'Settled text contains ' + JSON.stringify(expected) + ': observed ' + JSON.stringify(actual));
      else equal(actual, expected);
    }
    async function capture() {
      if (!page) return;
      const shot = async () => {
        const screenshot = path.join(input.output, caseId + '-' + shotRefs.length + '.png');
        await page.screenshot({path: screenshot, fullPage: true});
        shotRefs.push(screenshot);
        return screenshot;
      };
      const documentFacts = await page.evaluate(() => ({blank: !document.body.innerText.trim(),
        document: {scrollWidth: document.documentElement.scrollWidth},
        interactionScope: {modalDialogs: document.querySelectorAll('dialog:modal').length,
          inertRegions: document.querySelectorAll('[inert]').length}}));
      const base = {...documentFacts, route: new URL(page.url()).pathname, viewport: viewport || viewports[0], networkEvents: normalize(network), consoleEvents: normalize(consoleEvents), pageErrors: normalize(pageErrors)};
      pageMeasurements.push({...base, elements: [], screenshotRefs: [await shot()]});
      const query = 'button,input:not([type=hidden]),select,textarea,a[href],img';
      const elements = page.locator(query);
      const overlaps = new Set();
      // Measure each visible control in its own actual scrolled viewport. Normal
      // document scrolling is not ancestor clipping; coordinates are not mixed.
      for (let index = 0; index < await elements.count(); index++) {
        const element = elements.nth(index);
        // Native modal backdrops and explicit inert regions are not concurrent
        // interaction targets. Keep their pixels in screenshots, not overlap pairs.
        if (!await element.isVisible() || !await element.evaluate(node => {
          const modals = [...document.querySelectorAll('dialog:modal')];
          const modal = document.elementFromPoint(0, 0)?.closest('dialog:modal')
            || document.activeElement?.closest('dialog:modal') || (modals.length === 1 ? modals[0] : null);
          const inert = node.closest('[inert]');
          return (!modal || modal.contains(node)) && (!inert || (modal && !modal.contains(inert)));
        })) continue;
        await element.scrollIntoViewIfNeeded();
        const measurement = await element.evaluate((e, query) => {
          const modals = [...document.querySelectorAll('dialog:modal')];
          const modal = document.elementFromPoint(0, 0)?.closest('dialog:modal')
            || document.activeElement?.closest('dialog:modal') || (modals.length === 1 ? modals[0] : null);
          function fact(node) {
            const b = node.getBoundingClientRect();
            let clip = {left: 0, top: 0, right: innerWidth, bottom: innerHeight};
            for (let parent = node.parentElement; parent; parent = parent.parentElement) {
              const style = getComputedStyle(parent), box = parent.getBoundingClientRect();
              if (/(hidden|clip|auto|scroll)/.test(style.overflowX)) { clip.left = Math.max(clip.left, box.left); clip.right = Math.min(clip.right, box.right); }
              if (/(hidden|clip|auto|scroll)/.test(style.overflowY)) { clip.top = Math.max(clip.top, box.top); clip.bottom = Math.min(clip.bottom, box.bottom); }
            }
            const area = Math.max(0, Math.min(b.right, clip.right) - Math.max(b.left, clip.left)) * Math.max(0, Math.min(b.bottom, clip.bottom) - Math.max(b.top, clip.top));
            const label = node.getAttribute('aria-label') || node.getAttribute('alt') || Array.from(node.labels || []).map(x => x.innerText).join(' ') || node.innerText || '';
            return {name: label, role: node.tagName === 'IMG' ? 'img' : node.tagName.toLowerCase(), visible: true, enabled: !node.disabled,
              criticality: node.tagName === 'IMG' ? 'IMPORTANT' : 'CRITICAL', required: true,
              requiresVisibleLabel: ['INPUT', 'SELECT', 'TEXTAREA'].includes(node.tagName), visibleLabel: Boolean(label),
              textTruncated: node.scrollWidth > node.clientWidth + 2, truncationExtreme: node.scrollWidth > node.clientWidth + 2,
              box: {left: b.left, top: b.top, right: b.right, bottom: b.bottom, width: b.width, height: b.height, visibleRatio: b.width * b.height ? area / (b.width * b.height) : 0},
              ...(node.tagName === 'IMG' ? {src: node.currentSrc || node.src, complete: node.complete, naturalWidth: node.naturalWidth, naturalHeight: node.naturalHeight} : {})};
          }
          const own = fact(e), pairs = [];
          for (const [otherIndex, node] of Array.from(document.querySelectorAll(query)).entries()) {
            const inert = node.closest('[inert]');
            if (node === e || node.contains(e) || e.contains(node) || (inert && (!modal || modal.contains(inert)))
              || (modal && !modal.contains(node)) || !node.getClientRects().length || getComputedStyle(node).visibility === 'hidden') continue;
            const other = fact(node), a = own.box, b = other.box;
            if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom && other.criticality === 'CRITICAL' && own.criticality === 'CRITICAL') pairs.push({otherIndex, other});
          }
          return {own, pairs};
        }, query);
        const screenshotRefs = [await shot()];
        pageMeasurements.push({...base, elements: [measurement.own], screenshotRefs});
        for (const pair of measurement.pairs) {
          const key = [index, pair.otherIndex].sort((a, b) => a - b).join(':');
          if (!overlaps.has(key)) pageMeasurements.push({...base, elements: [measurement.own, pair.other], screenshotRefs});
          overlaps.add(key);
        }
      }
    }
    const produced = (value, provenance) => ({available: true, value, provenance});
    const rawProducers = {
      DOCUMENT: spec => control('evidence', {spec}),
      ASSETS: async spec => { await touchRuntime(); return control('evidence', {spec}); },
      LIFECYCLE: async spec => {
        if (spec.operation === 'bootstrap') {
          assertBinding(!readonlyBootstrap, 'Bootstrap observation cannot recursively request itself.');
          await ensureBootstrap();
        }
        if (spec.operation === 'bootstrap' && bootstrapEvidence && bootstrapEvidence.status !== 'PASS') throw new Fault(bootstrapEvidence.actualResult, bootstrapEvidence.failureOwner);
        return control('evidence', {spec});
      },
      ACTION_RESPONSE: async spec => {
        let value = actionResponses.get(spec.action);
        assertBinding(typeof spec.pointer === 'string' && (spec.pointer === '' || spec.pointer.startsWith('/')), 'Action evidence requires a JSON pointer.');
        for (const part of spec.pointer === '' ? [] : spec.pointer.slice(1).split('/')) {
          const key = part.replace(/~1/g, '/').replace(/~0/g, '~');
          value = value && Object.hasOwn(value, key) ? value[key] : undefined;
        }
        return value === undefined || value === null ? unavailable('Action response field is absent.') : produced(value, {action: spec.action, pointer: spec.pointer});
      },
      HTTP_OBSERVATION: async spec => {
        let binding = spec.request;
        if (spec.locationFromAction) {
          const location = actionResponses.get(spec.locationFromAction)?.headers.location;
          if (!location) return unavailable('Completed action supplied no Location header.');
          const target = new URL(location, runtime.urls.backend);
          assertBinding(target.origin === new URL(runtime.urls.backend).origin, 'Location evidence must remain on the owned backend.');
          binding = {...spec.request, method: 'GET', path: target.pathname + target.search};
        }
        const value = await call(binding, true);
        return produced(value, {sourceInteraction: http[http.length - 1].id, action: spec.locationFromAction || null});
      },
      BROWSER_MEASUREMENT: async spec => {
        if (!page || !loads.length) return unavailable('Served navigation has not completed.');
        const requested = viewports.find(v => v.name === spec.viewport);
        assertBinding(requested, 'Unknown declared measurement viewport.');
        viewport = requested;
        await page.setViewportSize({width: requested.width, height: requested.height});
        const start = pageMeasurements.length;
        await capture();
        return produced({pages: pageMeasurements.slice(start), screenshotRefs: [...shotRefs]}, {url: page.url(), viewport: requested, runtimeIdentity: runtime.identity});
      },
      DOM_VALUE: async spec => {
        assertBinding(spec.binding && (spec.binding.hook || spec.binding.css || spec.binding.testId) && !spec.binding.label && !spec.binding.text && !spec.binding.role,
          'Evidence controls require a stable technical identity, not a visible label.');
        const loc = await target(spec.binding);
        let value;
        try { value = await loc.inputValue(); }
        catch (error) { adapter('DOM_VALUE requires an input-value control: ' + error.message); }
        return produced(value, {binding: normalize(spec.binding), url: page.url()});
      }
    };
    const producers = Object.fromEntries(Object.entries(rawProducers).map(([name, producer]) => [name, async spec => {
      const scope = runtime.evidenceScopeId || runtime.identity;
      const result = await producer(spec);
      return {evidenceScopeId: scope, ...result};
    }]));
    const evidenceResolver = new EvidenceResolver({contract: caseBindings.evidence || {}, producers, consumer,
      identity: () => runtime.identity, scope: () => runtime.evidenceScopeId || runtime.identity,
      completed: key => steps.get(key) === 'COMPLETE', failures: evidenceFailures});
    const ctx = Object.freeze({
      evidence: Object.freeze({require: async name => {
        const handle = await evidenceResolver.require(name);
        if (handle) {
          observed++; reads.push({evidenceHandle: normalize(handle)});
          // Only a declared host lifecycle producer may import another case.
          // Arbitrary nested JSON from HTTP/documents is never receipt evidence.
          const nested = handle.provenance.producer === 'LIFECYCLE' && handle.value.caseReceipt;
          if (nested) {
            assertBinding(isDeepStrictEqual(normalize(nested.identity), input.receiptIdentity)
              && nested.contexts.every(c => isDeepStrictEqual(normalize(c), contextStamp())), 'Foreign or stale producer case receipt.');
            for (const row of nested.observations) if (!observations.some(o => o.id === row.id)) observations.push(normalize(row));
            for (const row of nested.assertions) if (!assertions.some(a => a.id === row.id)) assertions.push(normalize(row));
            for (const row of nested.claims) if (!claims.some(c => isDeepStrictEqual(c, normalize(row)))) claims.push(normalize(row));
          }
          const observation = record('PRODUCER', {producer: handle.provenance.producer, provenance: handle.provenance, capability: handle.capability});
          // Consumer assertions may inspect the retained value and its imported
          // observations; correlation includes both, without duplicating HTTP.
          correlation = [observation.id, ...(nested ? nested.observations.map(o => o.id) : [])];
        }
        return handle;
      }}),
      get runtime() { return Object.freeze(normalize(runtime)); },
      hook: (obligationId, kind = 'action', key = 'primary', recordKey) => Object.freeze(hookLookup.descriptor(hookContract, hookDeclarations, obligationId, kind, key, recordKey)),
      hookContext: async (obligationId, verify) => {
        const root = hookContract?.hooks.find(h => h.obligationId === obligationId);
        if (!root || typeof verify !== 'function') throw new Fault('Unknown hook context binding.', 'ACCEPTANCE_BINDING');
        const start = reads.length, checked = assertions.length;
        // Context verification remains a frozen customer callback: real login
        // and observed actor identity are business-specific, not a host DSL.
        hookContexts.add(obligationId);
        try {
          hookSetupDepth++;
          try { await precondition(verify); }
          finally { hookSetupDepth--; }
          if (!page || !loads.length || reads.length <= start || assertions.length <= checked) throw new Fault('Hook context requires navigation, fresh identity readback and assertions.', 'ACCEPTANCE_BINDING');
          reads.push({hookContext: obligationId, actor: root.actor, url: page.url()});
        } catch (error) { hookContexts.delete(obligationId); throw error; }
      },
      check, equal, precondition, http: binding => call(binding), observe, action, authorize, preserve,
      completed: key => steps.get(key) === 'COMPLETE',
      logout: async (actor, binding) => {
        const s = await session(actor);
        const value = await transport(s.client, binding, s.headers, false, s.info);
        revoked.set(actor, s);
        sessions.delete(actor);
        return value;
      },
      afterLogout: async (actor, binding) => {
        assertBinding(revoked.has(actor), 'Negative logout observation requires a completed logout.');
        const s = revoked.get(actor);
        return transport(s.client, binding, s.headers, false, s.info);
      },
      restart: async layer => { assertBinding(!readonlyBootstrap, 'Initial bootstrap observation cannot restart its producer.'); await touchRuntime(); const receipt = await control('restart', {layer}); await touchRuntime(); observed++; reads.push({restart: receipt}); record('LIFECYCLE', {operation: 'restart', receipt}); return receipt; },
      replaceRuntime: async () => {
        assertBinding(!readonlyBootstrap, 'Initial bootstrap observation cannot replace its producer.');
        await touchRuntime();
        // Replacement creates a pristine scope; reading its lifecycle receipt
        // does not consume that deployment's initial business observation.
        const receipt = await control('replaceRuntime', {}); observed++; reads.push({replaceRuntime: receipt}); record('LIFECYCLE', {operation: 'replaceRuntime', receipt}); return receipt;
      },
      resetCommand: async command => {
        assertBinding(mode === 'reset', 'Native reset command is only available at the reset boundary.');
        await touchRuntime();
        const receipt = await control('resetCommand', {command}); observed++; record('LIFECYCLE', {operation: 'resetCommand', receipt}); return receipt;
      },
      goto: async route => { const targetUrl = url('frontend', route); const p = await ensurePage(); await touchRuntime(); await p.goto(targetUrl); loads.push({url: p.url()}); observed++; record('BROWSER', {operation: 'navigate', url: p.url()}); },
      reload: async () => { const p = await ensurePage(); await touchRuntime(); await p.reload(); loads.push({url: p.url()}); actions.push({name: 'reload'}); observed++; record('BROWSER', {operation: 'reload', url: p.url()}); },
      click: binding => uiAction('click', binding), fill: (binding, value) => uiAction('fill', binding, value),
      select: (binding, value) => uiAction('select', binding, value), text, expectText,
      observeUI: async (kind, fn) => {
        assertBinding(['readBack', 'negative', 'authorization'].includes(kind) && typeof fn === 'function', 'Invalid UI observation binding.');
        const start = observed, checked = assertions.length, first = observations.length;
        await fn();
        assertBinding(observed > start && assertions.length > checked, 'UI evidence requires a new observation and assertion.');
        uiProof[kind] = {assertions: assertions.slice(checked), observations: observed - start};
        if (kind !== 'authorization') claims.push({kind: kind === 'negative' ? 'UI_NEGATIVE' : 'READ_BACK',
          observations: observations.slice(first).filter(o => assertions.slice(checked).some(a => a.observationIds.includes(o.id))).map(o => o.id),
          assertions: assertions.slice(checked).map(a => a.id)});
      },
      validateControl: async binding => {
        const witness = mode === 'validate' && hookDeclarations?.surfaces.some(row =>
          row.hookId === binding?.hook && row.obligationId === binding?.obligationId && row.kind === 'observable');
        const loc = await target(binding, witness ? 'witness' : 'validate');
        observed++; record('BROWSER', {operation: witness ? 'hookWitness' : 'control', binding});
        if (!witness && !await loc.isVisible()) customer('Required control is hidden.');
      },
      capture
    });
    let verdict = {status: 'PASS', failureOwner: '', actualResult: 'Frozen assertions satisfied.'};
    try {
      assertBinding(typeof fn === 'function', 'Missing binding callback: ' + id);
      await fn(ctx);
      const requiredHook = mode === 'browser' && hookContract?.hooks.find(h => h.obligationId === id);
      if (requiredHook && !exercisedHooks.has(requiredHook.hookId)) throw new Fault('Required primary hook was not exercised.', 'ACCEPTANCE_BINDING');
      if (readonlyBootstrap || ['backend', 'browser', 'bootstrap', 'reset'].includes(mode)) assertBinding(assertions.length > 0, 'Case returned without a business assertion.');
      if (!readonlyBootstrap && ['browser', 'visual', 'validate'].includes(mode)) assertBinding(page && loads.length, 'Browser binding did not navigate the real frontend.');
    } catch (error) {
      verdict = failed(error);
    } finally {
      if (page) {
        try { await capture(); } catch (captureError) { diagnostics.push({failureOwner: 'ENVIRONMENT', actualResult: 'Secondary browser capture failed: ' + captureError.message}); }
      }
      scopeListeners.delete(invalidate);
      for (const client of disposables) await client.dispose();
      if (browserContext) await browserContext.close();
    }
    const counterexample = assertions.find(assertion => assertion.passed === false && assertion.purpose !== 'PRECONDITION');
    if (counterexample) verdict = {status: 'FAIL', failureOwner: 'CUSTOMER_CODE', actualResult: counterexample.message};
    else if (verdict.status === 'PASS' && assertions.some(assertion => assertion.passed === false)) {
      verdict = {status: 'BLOCKED', failureOwner: ownerFor('ACCEPTANCE_ADAPTER'), actualResult: 'Required context precondition was not established.'};
    }
    const evidence = {...uiProof, capabilityResolution: evidenceResolver.receipts};
    if (reads.length) evidence.readBack = reads;
    if (effects.length) evidence.sideEffects = effects;
    const caseReceipt = {version: 'behavior-first-case-v1', caseId: id, identity: input.receiptIdentity, contexts, observations, assertions, claims, diagnostics,
      execution: verdict.status !== 'BLOCKED' ? 'EXECUTED' : verdict.failureOwner === 'FRAMEWORK' ? 'FRAMEWORK_ERROR' : 'BLOCKED_DEPENDENCY',
      customerFailure: verdict.status === 'FAIL' ? verdict.actualResult : null};
    const result = {obligationId: id, ...verdict, actualResult: verdict.status === 'PASS' ? assertions.map(a => a.message).join('; ') || verdict.actualResult : verdict.actualResult,
      httpInteractions: observations.filter(o => o.kind === 'HTTP'), evidence, caseReceipt};
    if (page) {
      const ui = save(caseId + '-ui', {actions, loads, assertions, pages: pageMeasurements});
      Object.assign(result, {browser: {launched: true}, pageLoads: loads, actions,
        browserEvidenceRefs: [ui], screenshotRefs: shotRefs, networkEvidenceRefs: [save(caseId + '-network', network)],
        consoleEvidenceRefs: [save(caseId + '-console', consoleEvents)], readBackEvidenceRefs: reads.length ? [save(caseId + '-readback', reads)] : [],
        networkEvents: network, consoleEvents: [...consoleEvents, ...pageErrors.map(text => ({type: 'error', text}))]});
    }
    return {result: redact(result), pages: redact(pageMeasurements), screenshotRefs: shotRefs};
  }
  try {
    validateEvidence(bindings.evidence || {}, Object.fromEntries(PRODUCERS.map(name => [name, true])));
    if (mode === 'inspect') {
      const ids = modality => input.plan.acceptanceObligations.filter(o => o.criticality === 'REQUIRED' && o.evidenceRequirements.includes(modality)).map(o => o.obligationId).sort();
      const capabilities = {};
      for (const [group, modality] of [['backend', 'BACKEND_API'], ['browser', 'BROWSER']]) {
        assertBinding(Object.keys(bindings[group] || {}).every(id => ids(modality).includes(id)), 'Binding IDs differ from frozen ' + modality + ' obligations.');
        capabilities[group] = {missingCallbacks: ids(modality).filter(id => typeof bindings[group]?.[id] !== 'function')};
      }
      capabilities.reset = {available: typeof bindings.reset === 'function' && typeof bindings.cleanState === 'function'};
      for (const group of ['visual', 'validate']) capabilities[group] = {available:
        Boolean(bindings[group] && Object.values(bindings[group]).length && Object.values(bindings[group]).every(f => typeof f === 'function'))};
      return {status: 'PASS', browserLaunched: false, capabilities};
    }
    if (['backend', 'browser'].includes(mode)) {
      const results = [];
      assertBinding(new Set(input.covered).size === input.covered.length, 'Duplicate obligation bindings.');
      assertBinding(Object.keys(bindings[mode] || {}).every(id => input.covered.includes(id)), 'Callback IDs must belong to frozen stage obligation bindings.');
      for (const id of input.covered) results.push((await isolatedCase(id, b => b[mode]?.[id])).result);
      return {schemaVersion: 1, results, runEvidence: {browser: {launched: Boolean(browser)}, bootstrapEvidence, evidenceFailures: [...evidenceFailures.values()]}};
    }
    if (mode === 'reset' || mode === 'bootstrap') {
      const value = await runCase(mode, b => mode === 'reset' ? async ctx => {
        assertBinding(typeof b.reset === 'function' && typeof b.cleanState === 'function', 'Reset and clean-state bindings are required.');
        await b.reset(ctx);
        await b.cleanState(ctx);
      } : b.bootstrap);
      return {schemaVersion: 1, ...value.result, stage3RuntimeIdentity: runtime.identity, stage4RuntimeIdentity: runtime.identity,
        resetAction: 'executed', cleanStateVerification: value.result.status, buildArtifactReuse: true};
    }
    assertBinding(['visual', 'validate'].includes(mode), 'Unknown binding runner mode.');
    const callbacks = bindings[mode];
    assertBinding(callbacks && typeof callbacks === 'object' && Object.keys(callbacks).length > 0, 'Missing host page bindings.');
    const pages = [], shots = [], checks = [];
    for (const name of Object.keys(callbacks)) {
      for (const viewport of (mode === 'visual' ? viewports : [viewports[0]])) {
        const value = await isolatedCase(name + '-' + viewport.name, b => b[mode][name], viewport, name);
        checks.push(value.result); pages.push(...value.pages); shots.push(...value.screenshotRefs);
      }
    }
    if (mode === 'validate' && !checks.some(x => x.status === 'FAIL')) {
      for (const hook of hookDeclarations?.surfaces || []) {
        if (!witnessedHooks.has(hook.hookId)) checks.push({obligationId: 'witness:' + hook.hookId,
          status: 'BLOCKED', failureOwner: 'ACCEPTANCE_BINDING',
          actualResult: 'Host validation omitted a declared hook witness.'});
      }
    }
    const blocked = checks.find(x => x.status === 'BLOCKED');
    const failure = checks.find(x => x.status === 'FAIL');
    // Missing required customer controls do not invalidate a structurally valid
    // binding; live Stage 4 still executes and records that customer failure.
    return {schemaVersion: 1, status: blocked ? 'BLOCKED' : mode === 'validate' ? 'PASS' : failure ? 'FAIL' : 'PASS',
      failureOwner: blocked?.failureOwner || failure?.failureOwner || '', actualResult: blocked?.actualResult || failure?.actualResult || 'Host collection complete.',
      pages, viewportSet: viewports, screenshotRefs: shots, checks};
  } finally { if (browser) await browser.close(); activeBrowser = undefined; }
}

(async () => {
  const input = JSON.parse((await incoming.next()).value);
  let result;
  try { result = await main(input); }
  catch (error) { result = {status: 'BLOCKED', failureOwner: error.owner || 'ACCEPTANCE_ADAPTER', actualResult: error.message, schemaVersion: 1, results: []}; }
  send({type: 'result', value: result});
  lines.close();
})().catch(error => { process.stderr.write(error.stack + '\n'); process.exitCode = 1; });
