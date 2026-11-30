"""Lifecycle contracts for pipeline artifacts, not individual customer files."""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from typing import Callable


class ContractError(RuntimeError):
    owner = "FRAMEWORK"


class ArtifactUnavailable(RuntimeError):
    def __init__(self, artifact, reason, owner="FRAMEWORK", root_cause=None):
        super().__init__(f"{artifact}: {reason}")
        self.artifact = artifact
        self.owner = owner
        self.root_cause = root_cause or {"artifact": artifact, "owner": owner, "reason": reason}


@dataclass(frozen=True)
class Artifact:
    id: str
    validate: Callable
    external: bool = False
    semantics: str = "required"
    authority: str = "FRAMEWORK"


@dataclass(frozen=True)
class Capability:
    id: str
    requires: tuple
    produces: tuple
    execute: Callable
    observes: tuple = ()


@dataclass(frozen=True)
class Materialized:
    value: object
    status: str = "READY"
    reason: str = ""


def write_native_summary(path, value):
    """Serialize native capability results, then atomically create a new report."""
    def encode(item):
        if isinstance(item, Materialized):
            if item.status not in {"READY", "DEGRADED", "NOT_APPLICABLE"}:
                raise ContractError("Invalid materialization state in report")
            return {"materialization": {"status": item.status, "reason": item.reason}, "value": item.value}
        raise TypeError("Unsupported native report value: " + type(item).__name__)

    payload = json.dumps(value, default=encode, allow_nan=False, indent=2, ensure_ascii=False) + "\n"
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        # Same-directory link is atomic and refuses to overwrite retained evidence.
        os.link(temporary, path)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


class ArtifactGraph:
    def __init__(self, artifacts, capabilities, terminals):
        self.artifacts = list(artifacts)
        self.capabilities = list(capabilities)
        self.terminals = tuple(terminals)

    def validate(self, roots):
        specs = {a.id: a for a in self.artifacts}
        if len(specs) != len(self.artifacts):
            raise ContractError("Duplicate artifact declarations")
        if len({c.id for c in self.capabilities}) != len(self.capabilities):
            raise ContractError("Duplicate capability declarations")
        producers = {key: [] for key in specs}
        for capability in self.capabilities:
            if not callable(capability.execute) or not capability.produces:
                raise ContractError(f"Missing executable producer: {capability.id}")
            for key in capability.requires + capability.observes + capability.produces:
                if key not in specs:
                    raise ContractError(f"Unknown required artifact {key} in {capability.id}")
            for key in capability.produces:
                producers[key].append(capability)
        for key, spec in specs.items():
            if spec.semantics not in {"required", "degradable", "optional"} or not callable(spec.validate):
                raise ContractError(f"Invalid artifact contract: {key}")
            count = len(producers[key])
            if spec.external:
                if count:
                    raise ContractError(f"External root {key} has a competing producer")
                if key not in roots:
                    raise ContractError(f"Missing external root: {key}")
                spec.validate(roots[key])
            elif count != 1:
                raise ContractError(f"Artifact {key} requires exactly one producer; found {count}")
        if set(roots) != {a.id for a in self.artifacts if a.external}:
            raise ContractError("Unknown external roots")
        complete = set()

        def visit(key, trail):
            if key not in specs:
                raise ContractError(f"Unknown terminal artifact: {key}")
            if key in trail:
                raise ContractError("Dependency cycle: " + " -> ".join(trail + [key]))
            if key in complete:
                return
            if not specs[key].external:
                for parent in producers[key][0].requires + producers[key][0].observes:
                    visit(parent, trail + [key])
            complete.add(key)

        for key in specs:
            visit(key, [])
        for key in self.terminals:
            visit(key, [])
        if not self.terminals:
            raise ContractError("No terminal delivery/result path declared")
        return {key: items[0] for key, items in producers.items() if items}

    def describe(self):
        return {"artifacts": [{"artifact": a.id, "authority": a.authority,
                "external": a.external, "semantics": a.semantics,
                "producers": [c.id for c in self.capabilities if a.id in c.produces],
                "consumers": [c.id for c in self.capabilities if a.id in c.requires + c.observes]}
                for a in self.artifacts], "capabilities": [{"capability": c.id,
                "requires": list(c.requires), "observes": list(c.observes), "produces": list(c.produces)}
                for c in self.capabilities], "terminals": list(self.terminals)}


class ArtifactStore:
    def __init__(self, graph, roots, trace_path, persistence=None):
        self.graph = graph
        self.producers = graph.validate(roots)
        self.specs = {a.id: a for a in graph.artifacts}
        self.values = dict(roots)
        self.trace_path = Path(trace_path)
        self.invocations = []
        self.attempted = set()
        self.persistence = persistence
        self.states = {a.id: {"artifact": a.id, "producer": "EXTERNAL" if a.external else self.producers[a.id].id,
            "prerequisites": [] if a.external else list(self.producers[a.id].requires),
            "observedDependencies": [] if a.external else list(self.producers[a.id].observes),
            "consumers": [c.id for c in graph.capabilities if a.id in c.requires + c.observes],
            "status": "READY" if a.external else "NOT_READY", "materializedAt": None,
            "authority": a.authority, "semantics": a.semantics} for a in graph.artifacts}
        for key, value in roots.items():
            self.states[key]["materializedAt"] = datetime.now(timezone.utc).isoformat()
            if isinstance(value, dict) and "path" in value:
                self.states[key]["path"] = value["path"]
        self.persist()

    def persist(self):
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        self.trace_path.write_text(json.dumps({"artifacts": self.states, "producerInvocations": self.invocations},
                                             indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def require(self, key):
        if key not in self.specs:
            raise ContractError(f"Unknown requested artifact: {key}")
        state = self.states[key]
        if state["status"] in {"READY", "DEGRADED"}:
            try:
                self.specs[key].validate(self.values[key])
            except Exception as exc:
                state.update(status="FAILED", owner="FRAMEWORK", reason=str(exc))
                self.persist()
                raise ArtifactUnavailable(key, str(exc)) from exc
            return self.values[key]
        if state["status"] in {"FAILED", "NOT_APPLICABLE"}:
            raise ArtifactUnavailable(key, state.get("reason", state["status"]), state.get("owner", "FRAMEWORK"), state.get("rootCause"))
        producer = self.producers[key]
        try:
            inputs = {dep: self.require(dep) for dep in producer.requires}
            # Reporting/packaging consumes failure evidence without treating it as readiness.
            for dep in producer.observes:
                try:
                    inputs[dep] = self.require(dep)
                except ArtifactUnavailable:
                    inputs[dep] = {"status": "BLOCKED", "artifactFailure": dict(self.states[dep])}
            if producer.id in self.attempted:
                raise ContractError(f"Producer may only execute once: {producer.id}")
            self.attempted.add(producer.id)
            event = {"producer": producer.id, "startedAt": datetime.now(timezone.utc).isoformat(), "status": "RUNNING"}
            self.invocations.append(event)
            self.persist()
            if self.persistence:
                self.persistence.begin(producer, inputs)
            outputs = producer.execute(inputs)
            if not isinstance(outputs, dict) or set(outputs) != set(producer.produces):
                raise ContractError(f"Producer output set differs from declaration: {producer.id}")
            validated = {}
            for artifact, output in outputs.items():
                item = output if isinstance(output, Materialized) else Materialized(output)
                spec = self.specs[artifact]
                if item.status not in {"READY", "DEGRADED", "NOT_APPLICABLE"}:
                    raise ContractError(f"Invalid materialization state for {artifact}")
                if item.status == "DEGRADED" and (spec.semantics != "degradable" or not item.reason):
                    raise ContractError(f"Undeclared degradation for {artifact}")
                if item.status == "NOT_APPLICABLE" and spec.semantics != "optional":
                    raise ContractError(f"Required artifact cannot be omitted: {artifact}")
                if item.status != "NOT_APPLICABLE":
                    spec.validate(item.value)
                validated[artifact] = item
            if self.persistence:
                self.persistence.commit(producer, inputs, validated)
            for artifact, item in validated.items():
                self.values[artifact] = item.value
                self.states[artifact].update(status=item.status, reason=item.reason,
                    materializedAt=datetime.now(timezone.utc).isoformat())
                if isinstance(item.value, dict) and "path" in item.value:
                    self.states[artifact]["path"] = item.value["path"]
                if isinstance(item.value, dict) and "paths" in item.value:
                    self.states[artifact]["paths"] = item.value["paths"]
            event["status"] = "COMPLETE"
        except Exception as exc:
            owner = getattr(exc, "owner", "FRAMEWORK")
            root_cause = exc.root_cause if isinstance(exc, ArtifactUnavailable) else {
                "artifact": key, "producer": producer.id, "owner": owner, "reason": str(exc)}
            for artifact in producer.produces:
                self.states[artifact].update(status="FAILED", owner=owner, reason=str(exc), rootCause=root_cause)
            if producer.id in self.attempted:
                for event in self.invocations:
                    if event["producer"] == producer.id:
                        event.update(status="FAILED", owner=owner, reason=str(exc))
            self.persist()
            raise ArtifactUnavailable(key, str(exc), owner, root_cause) from exc
        self.persist()
        return self.require(key)
