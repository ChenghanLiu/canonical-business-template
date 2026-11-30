"""Thin future campaign entry. Historical evidence scripts are not migrated."""

from canonical_runner import run


def run_campaign(systems):
    return [{"runId": system["configuration"]["runId"], "result": run(
        system["requirements"], system["configuration"], system["destination"])} for system in systems]
