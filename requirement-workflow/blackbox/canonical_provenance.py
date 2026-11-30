"""Persist the existing canonical DAG's values without changing its scheduler."""

import inspect
from pathlib import Path

from artifact_compatibility import PROOF_FILES, contract_hash
from artifact_contract import ContractError
from freeze import data_hash
from resume_provenance import CompletionJournal, file_witnesses, identity, plan_resume, verdict

SOURCE_ARTIFACTS = {"CUSTOMER_SOURCE", "ENGINEERED_SOURCE", "CUSTOMER_SOURCE_SNAPSHOT", "FINAL_SOURCE_SNAPSHOT"}


def witnesses(key, value):
    result = file_witnesses(value)
    if key == "FINAL_RESULT" and value.get("artifactTrace"):
        # Progress tracing is mutable telemetry, never completion authority.
        result.pop(value["artifactTrace"], None)
    if key in SOURCE_ARTIFACTS or key == "ENGINEERING_RESULT":
        path = value.get("path") or value.get("customerWorkspace")
        if path:
            result.update(identity([path]))
    return result


def value_identity(key, value):
    return data_hash(dict(value=value, witnesses=witnesses(key, value)))


def artifact_contract(key, producer, validator):
    files = []
    if key == "CUSTOMER_SOURCE":
        files += ["generation/schemas/generation-result-v1.schema.json"]
    if key == "STABLE_HOOK_MANIFEST":
        files += ["acceptance_hooks.py"]
    if key == "GENERATION_PROMPT":
        from generation.prompt_compiler import PROMPT_MODULES, BLACKBOX_DIR
        files += ["generation/prompt_compiler.py", "generation/ui_brief.py"]
        files += [str(path.relative_to(BLACKBOX_DIR)) for _, _, path in PROMPT_MODULES]
    if key in {"AUTHORED_BINDINGS", "FROZEN_BINDINGS", "ADAPTER_AUTHORING_PROMPT", "REVALIDATION_CONTEXT",
               "ACCEPTANCE_RESULT", "CANONICAL_FINDINGS", "REPAIR_CONTEXT", "FINAL_ACCEPTANCE"}:
        files += list(PROOF_FILES)
    if key in {"ACCEPTANCE", "SEMANTIC_RESULT", "ASSUMPTIONS"}:
        files += ["compiler.py", "semantic_compiler.py", "requirement_resolution.py", "quality.py", "freeze.py",
                  "generation/provider/structured.py", "generation/provider/availability.py"]
    if key in {"CUSTOMER_INTERFACE_MANIFEST", "RUNTIME_CONFIGURATION", "CUSTOMER_SOURCE_SNAPSHOT"}:
        files += ["generation/stage2_runtime.py"]
    if key in {"ACCEPTANCE_RESULT", "CANONICAL_FINDINGS", "REPAIR_CONTEXT", "FINAL_ACCEPTANCE"}:
        files += ["acceptance_revalidation.py", "backend_acceptance/backend_acceptance.py",
                  "browser_acceptance/browser_acceptance.py", "visual_qa/visual_qa.py", "acceptance_findings.py"]
    if key in {"REPAIR_RESULT", "FINAL_ACCEPTANCE", "EARLY_REPAIR_RESULT"}:
        files += ["repair/bounded_repair.py", "findings.py"]
    if key in {"DELIVERY_RESULT", "DELIVERY_CONTEXT", "FINAL_SOURCE_SNAPSHOT"}:
        files += ["delivery/portable_delivery.py"]
    if key == "ENGINEERING_RESULT":
        files += ["generation/provider/boundary.py", "generation/stage2_runtime.py"]
    from canonical_services import NativeServices
    service = {"AcceptanceCompiler": "compile", "WholeAppGenerator": "generate", "EarlyCustomerRepair": "early_repair",
        "InterfaceExtractor": "interface", "BindingAuthor": "author", "HostBindingFreezer": "freeze",
        "RealAcceptance": "validate", "BoundedCustomerRepair": "repair", "PortableDelivery": "deliver"}.get(producer.id)
    service_contract = inspect.getsource(getattr(NativeServices, service)) if service else None
    if key == "FINAL_RESULT":
        from canonical_runner import canonical_result
        service_contract = inspect.getsource(canonical_result)
    return data_hash(dict(schema="canonical-artifact-v1", producer=inspect.getsource(producer.execute), service=service_contract,
        validator=inspect.getsource(validator), contracts=contract_hash(tuple(sorted(set(files))))))


class CanonicalProvenance:
    def __init__(self, directory, lineage, graph):
        self.journal = CompletionJournal(directory, lineage)
        self.graph = graph
        self.specs = {a.id: a for a in graph.artifacts}

    def begin(self, producer, inputs):
        self.journal.begin(producer.id, {k: value_identity(k, v) for k, v in inputs.items()},
                           {"protocol": "canonical-commit-v1"})

    def commit(self, producer, inputs, outputs):
        payload = {k: dict(value=item.value, materialization=item.status, reason=item.reason,
            contract=artifact_contract(k, producer, self.specs[k].validate), witnesses=witnesses(k, item.value))
            for k, item in outputs.items()}
        self.journal.commit(producer.id, payload)

    def classify(self, roots):
        self.graph.validate(roots)
        values = dict(roots)
        result = {k: verdict("REUSABLE", "Current external authority") for k in roots}
        pending = list(self.graph.capabilities)
        while pending:
            progressed = False
            for cap in list(pending):
                if not all(k in result for k in cap.requires + cap.observes):
                    continue
                progressed = True
                pending.remove(cap)
                inputs = {k: values[k] for k in cap.requires + cap.observes if k in values}
                check = self.journal.inspect(cap.id, {k: value_identity(k, v) for k, v in inputs.items()},
                                             {"protocol": "canonical-commit-v1"})
                for key in cap.produces:
                    row = dict(check)
                    row.pop("outputs", None)
                    if check["classification"] == "REUSABLE":
                        item = check["outputs"].get(key, {})
                        try:
                            if item.get("contract") != artifact_contract(key, cap, self.specs[key].validate):
                                row = verdict("INCOMPATIBLE", "Producer/consumer contract changed")
                            elif identity(item["witnesses"]) != item["witnesses"]:
                                row = verdict("STALE", "Persisted file or source identity changed")
                            elif item.get("materialization") not in {"READY", "DEGRADED"}:
                                row = verdict("UNKNOWN", "Artifact was not materialized authoritatively")
                            else:
                                self.specs[key].validate(item["value"])
                                values[key] = item["value"]
                                if key == "REPAIR_CONTEXT":
                                    from findings import is_repairable
                                    row["customerRepairable"] = any(is_repairable(f) for f in item["value"].get("findings", []))
                        except (KeyError, ValueError, TypeError, OSError, ContractError) as exc:
                            row = verdict("UNKNOWN", str(exc))
                    result[key] = row
            if not progressed:
                raise ContractError("Cannot order persisted graph")
        self.reusable_values = values
        return plan_resume(self.graph, result)

    def publish_report(self, roots, output):
        """Republish only from fully proven native evidence; no capability replay."""
        from canonical_runner import canonical_result
        from artifact_contract import write_native_summary
        plan = self.classify(roots)
        if any(key != "FINAL_RESULT" for key in plan["invalid"]):
            raise ContractError("Cannot reconstruct report from incomplete/stale native evidence")
        report = next(c for c in self.graph.capabilities if "FINAL_RESULT" in c.produces)
        target = Path(output).resolve()
        protected = [self.journal.directory.parent]
        protected += [Path(self.reusable_values[k]["path"]).resolve()
                      for k in ("CUSTOMER_SOURCE", "ENGINEERED_SOURCE") if k in self.reusable_values]
        if any(target == root or root in target.parents for root in protected):
            raise ContractError("Report recovery requires new evidence outside historical run and customer source")
        inputs = {key: self.reusable_values[key] for key in report.requires + report.observes}
        result = canonical_result(inputs, {}, 0, None)
        result["reconstructedFrom"] = {k: v.get("receiptHash") for k, v in plan["artifacts"].items()
                                       if v.get("receiptHash") and k != "FINAL_RESULT"}
        write_native_summary(target, result)
        return result
