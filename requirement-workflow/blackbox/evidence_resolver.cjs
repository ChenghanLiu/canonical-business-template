'use strict';

// Runtime observations only. Frozen business assertions remain in bindings.
const freeze = value => {
  if (value && typeof value === 'object') {
    Object.values(value).forEach(freeze);
    Object.freeze(value);
  }
  return value;
};
class EvidenceFault extends Error {
  constructor(message, owner = 'ACCEPTANCE_ADAPTER', detail) {
    super(message); this.owner = owner; this.evidenceFailure = detail;
  }
}
const invalid = message => { throw new EvidenceFault(message); };
const unavailable = reason => ({available: false, reason});
const PRODUCERS = ['DOCUMENT', 'ASSETS', 'LIFECYCLE', 'ACTION_RESPONSE', 'HTTP_OBSERVATION', 'BROWSER_MEASUREMENT', 'DOM_VALUE'];

function validate(contract, producers) {
  if (!contract || typeof contract !== 'object' || Array.isArray(contract)) invalid('Malformed evidence declaration.');
  const capabilities = contract.capabilities || {}, consumers = contract.consumers || {};
  for (const [id, row] of Object.entries(capabilities)) {
    if (!id || !row || !Object.hasOwn(producers, row.producer) || typeof row.semantic !== 'string' || !row.semantic) invalid('Unknown evidence producer or semantic identity: ' + id);
    if (row.after !== undefined && (!Array.isArray(row.after) || row.after.some(x => typeof x !== 'string' || !x))) invalid('Malformed evidence action dependency: ' + id);
    if (row.producer === 'LIFECYCLE' && row.operation === 'bootstrap' && row.after?.length) invalid('Initial bootstrap cannot depend on later business actions.');
    for (const dependency of [row.action, row.locationFromAction].filter(x => x !== undefined)) {
      if (typeof dependency !== 'string' || !row.after?.includes(dependency)) invalid('Action-derived evidence must declare its producer dependency: ' + id);
    }
  }
  for (const needs of Object.values(consumers)) {
    if (!needs || typeof needs !== 'object' || Array.isArray(needs)) invalid('Malformed evidence consumer.');
    for (const need of Object.values(needs)) {
      if (!need || !Array.isArray(need.anyOf) || !need.anyOf.length || new Set(need.anyOf).size !== need.anyOf.length || typeof need.semantic !== 'string' || (need.required !== undefined && typeof need.required !== 'boolean')) invalid('Malformed evidence requirement.');
      for (const id of need.anyOf) if (!capabilities[id] || capabilities[id].semantic !== need.semantic) invalid('Evidence alternative must declare the same semantic identity: ' + id);
    }
  }
}

class EvidenceResolver {
  constructor({contract = {}, producers, consumer, identity, scope, completed, failures = new Map()}) {
    validate(contract, producers);
    this.contract = freeze(JSON.parse(JSON.stringify(contract)));
    Object.assign(this, {producers, consumer, identity, completed, failures});
    this.scope = scope || (() => identity);
    this.strictScope = Boolean(scope);
    this.receipts = [];
  }
  async require(name) {
    const need = this.contract.consumers?.[this.consumer]?.[name];
    if (!need) invalid('Undeclared evidence requirement: ' + name);
    const scope = this.scope();
    const missing = [];
    for (const id of need.anyOf) {
      const spec = this.contract.capabilities[id];
      const pending = (spec.after || []).filter(key => !this.completed(key));
      let produced;
      if (pending.length) produced = unavailable('Producer actions not complete: ' + pending.join(', '));
      else {
        try { produced = await this.producers[spec.producer](spec); }
        catch (error) {
          if (error.owner) throw error;
          throw new EvidenceFault('Host evidence producer failed: ' + error.message, 'FRAMEWORK');
        }
      }
      if (!produced || typeof produced.available !== 'boolean') throw new EvidenceFault('Host producer returned an invalid evidence envelope.', 'FRAMEWORK');
      if (!produced.available) {
        const owner = produced.failureOwner;
        if (owner && !['ENVIRONMENT', 'FRAMEWORK', 'ACCEPTANCE_ADAPTER'].includes(owner)) throw new EvidenceFault('Invalid unavailable-evidence owner.', 'FRAMEWORK');
        missing.push({capability: id, reason: produced.reason, pendingActions: pending,
          ...(owner ? {failureOwner: owner, evidence: produced.evidence} : {})});
        continue;
      }
      if (this.scope() !== scope || (this.strictScope && produced.evidenceScopeId !== scope)) {
        missing.push({capability: id, reason: 'Producer evidence belongs to a stale runtime instance.', pendingActions: pending}); continue;
      }
      if (!Object.hasOwn(produced, 'value') || !produced.provenance) throw new EvidenceFault('Host producer omitted value/provenance.', 'FRAMEWORK');
      const snapshot = freeze(JSON.parse(JSON.stringify({identity: typeof this.identity === 'function' ? this.identity() : this.identity, evidenceScopeId: scope, capability: id, semantic: need.semantic,
        value: produced.value, provenance: {producer: spec.producer, ...produced.provenance}, alternativesUnavailable: missing})));
      // Accessors revoke retained nested handles too; audit snapshots remain immutable history.
      const guard = value => {
        if (!value || typeof value !== 'object') return value;
        const result = Array.isArray(value) ? [] : {};
        for (const [key, item] of Object.entries(value)) {
          const nested = guard(item);
          Object.defineProperty(result, key, {enumerable: true, get: () => {
            if (this.scope() !== scope) invalid('Stale runtime evidence handle. Request current-instance evidence.');
            return nested;
          }});
        }
        return Object.freeze(result);
      };
      this.receipts.push({consumer: this.consumer, requirement: name, capability: id, identity: snapshot.identity, evidenceScopeId: scope, provenance: snapshot.provenance});
      return guard(snapshot);
    }
    const key = JSON.stringify([scope, need.semantic, missing]);
    const prior = this.failures.get(key);
    const detail = {code: 'BLOCKED_EVIDENCE_CAPABILITY', primaryFailureId: prior?.primaryFailureId || 'evidence-' + (this.failures.size + 1),
      classification: prior ? 'CASCADE' : 'PRIMARY', consumer: this.consumer, requirement: name, missing};
    if (need.required === false) { this.receipts.push({...detail, classification: 'OPTIONAL_UNAVAILABLE'}); return null; }
    if (!prior) this.failures.set(key, detail);
    const owners = new Set(missing.map(item => item.failureOwner || 'ACCEPTANCE_ADAPTER'));
    throw new EvidenceFault('Required evidence capability unavailable: ' + name,
      owners.size === 1 ? [...owners][0] : 'ACCEPTANCE_ADAPTER', detail);
  }
}
module.exports = {EvidenceResolver, EvidenceFault, validate, unavailable, PRODUCERS};
