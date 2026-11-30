"""Small capability-level policy helpers for completion-first orchestration."""

CAPABILITIES = (
    "requirements_resolution", "semantic_compilation", "acceptance_freeze", "hook_assignment",
    "whole_app_generation", "backend_build", "frontend_build", "asset_acquisition",
    "backend_runtime", "frontend_runtime", "api_acceptance", "browser_acceptance",
    "visual_acceptance", "customer_repair", "delivery_packaging", "fresh_restore_verification",
)

DEPENDENCIES = {
    "semantic_compilation": ("requirements_resolution",),
    "acceptance_freeze": ("requirements_resolution", "semantic_compilation"),
    "hook_assignment": ("acceptance_freeze", "whole_app_generation"),
    "whole_app_generation": ("requirements_resolution", "acceptance_freeze"),
    "backend_build": ("whole_app_generation",),
    "frontend_build": ("whole_app_generation",),
    "asset_acquisition": ("whole_app_generation",),
    "backend_runtime": ("backend_build",),
    "frontend_runtime": ("frontend_build",),
    "api_acceptance": ("backend_runtime", "acceptance_freeze"),
    "browser_acceptance": ("frontend_runtime", "acceptance_freeze"),
    "visual_acceptance": ("frontend_runtime", "acceptance_freeze"),
    "customer_repair": ("whole_app_generation",),
    "delivery_packaging": ("whole_app_generation",),
    "fresh_restore_verification": ("delivery_packaging",),
}

FATAL_STATUSES = {"BLOCKED_FATAL_ENVIRONMENT", "BLOCKED_FATAL_PROVIDER", "BLOCKED_FATAL_FRAMEWORK", "INCOMPLETE_UNSAFE"}


def capability_graph():
    return {name: {"requires": list(DEPENDENCIES.get(name, ())), "status": "NOT_RUN"} for name in CAPABILITIES}


def can_execute(graph, capability):
    return all(graph.get(dep, {}).get("status") in {"PASS", "DEGRADED", "COMPLETED_WITH_FINDINGS"} for dep in DEPENDENCIES.get(capability, ()))


def pipeline_outcome(graph, findings=()):
    findings = list(findings)
    if any(item.get("severity") == "FATAL" for item in findings):
        return "INCOMPLETE_UNSAFE"
    if findings or any(item.get("status") == "DEGRADED" for item in graph.values()):
        return "COMPLETED_WITH_FINDINGS"
    return "PASS"


def hard_stop_record(blocker_id, owner, capability, reason, impossible, independent):
    if not all(isinstance(value, str) and value.strip() for value in [blocker_id, owner, capability, reason]):
        raise ValueError("hard-stop records require blockerId, owner, capability and reason")
    return {"blockerId": blocker_id, "owner": owner, "failedCapability": capability,
            "reason": reason, "downstreamCapabilitiesProvenImpossible": list(impossible),
            "downstreamCapabilitiesStillIndependent": list(independent)}
