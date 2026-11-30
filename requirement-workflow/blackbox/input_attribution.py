"""Keep observed process failure distinct from unproven customer causality."""


def unavailable_inputs(assets):
    # Presentation quality can remain degraded after its local dependency exists.
    return [item for item in assets.get('unavailableAssets', [])
            if item.get('state') != 'LOCAL_PRESENTATION_FALLBACK']


def unavailable_input_attribution(assets, observed_failure):
    if (not isinstance(assets, dict) or assets.get("status") != "DEGRADED"
            or assets.get("failureOwner") != "ENVIRONMENT"
            or assets.get("executionSafe") is not True or not unavailable_inputs(assets)):
        return None
    return {
        "state": "CUSTOMER_CAUSALITY_UNPROVEN_WITH_UNAVAILABLE_INPUTS",
        "observedFailure": observed_failure,
        "unavailableInputs": unavailable_inputs(assets),
        "repairable": False,
    }


def attribute_process_failure(result, assets):
    if result.get("status") != "FAIL" or result.get("failureOwner", "CUSTOMER_CODE") != "CUSTOMER_CODE":
        return result
    commands = [result] + [row["result"] for row in result.get("commands", [])
                           if isinstance(row.get("result"), dict)]
    failed = [row for row in commands if row.get("status") == "FAIL"
              and type(row.get("exitCode")) is int and row["exitCode"] != 0]
    if not failed:
        return result
    detail = result.get("reason") or failed[0].get("stderr") or failed[0].get("stdout") or "Process exited nonzero."
    attribution = unavailable_input_attribution(assets, detail)
    if attribution is None:
        return result
    return dict(result, failureOwner="ENVIRONMENT", repairable=False, failureAttribution=attribution,
                reason="Process failed with unavailable external source inputs; customer causality is unproven. " + detail)
