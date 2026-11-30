"""One diagnostic policy for native browser judgment and visual inspection."""

import re
from urllib.parse import urljoin


HTTP_CLIENT_RESPONSE_MESSAGE = re.compile(
    r"^Failed to load resource: the server responded with a status of (4[0-9]{2})(?:\s*\([^\r\n]*\))?\s*$")


def handled_response_diagnostic(event, network):
    match = HTTP_CLIENT_RESPONSE_MESSAGE.fullmatch(str(event.get("text", "")))
    url = (event.get("location") or {}).get("url")
    if not match or not url:
        return False
    status = int(match.group(1))
    related = [item for item in network if item.get("url") == url
               and item.get("status") == status and not item.get("failed")]
    return bool(related) and all(item.get("resourceType") in {"fetch", "xhr", "document"}
        or (status in {401, 403} and item.get("resourceType") is None) for item in related)


def critical_network_errors(page):
    return [item for item in page.get("networkEvents") or [] if item.get("failed")
            or (isinstance(item.get("status"), int) and item["status"] >= 500)]


def critical_console_errors(page):
    ignored = [str(item) for item in page.get("ignoredConsoleErrorSubstrings") or []]
    return [item for item in page.get("consoleEvents") or []
            if str(item.get("type", "")).lower() == "error"
            and not any(pattern in str(item.get("text", "")) for pattern in ignored)
            and not handled_response_diagnostic(item, page.get("networkEvents") or [])]


def unavailable_asset_resources(context):
    """Read host-validated source dependencies, never binding-authored claims."""
    from generation.demo_assets import check_assets
    from input_attribution import unavailable_input_attribution
    context.values()
    receipt = check_assets(context.workspace, acquire=False)
    attribution = unavailable_input_attribution(receipt, "Browser resource unavailable")
    if attribution is None:
        return {}
    return {urljoin(base, item["publicPath"]): item
            for base in context.frontend_urls for item in attribution["unavailableInputs"]}


def unavailable_image_diagnostic(event, page, resources):
    """Correlate only missing-image responses, not arbitrary JS or server errors."""
    url = (event.get("location") or {}).get("url")
    match = HTTP_CLIENT_RESPONSE_MESSAGE.fullmatch(str(event.get("text", "")))
    if url not in resources or not match or int(match.group(1)) != 404:
        return None
    related = [item for item in page.get("networkEvents") or [] if item.get("url") == url]
    if not related or not all(item.get("resourceType") == "image" and item.get("status") == 404
                              and not item.get("failed") for item in related):
        return None
    return {"url": url, "dependency": resources[url], "consoleEvent": event, "networkEvents": related}
