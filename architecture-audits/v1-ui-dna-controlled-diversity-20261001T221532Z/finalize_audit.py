"""Summarize verified read-only audit results without touching prior artifacts."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def read(name):
    return json.loads((OUT / name).read_text())


preservation = read("preservation-result.json")
customers = read("customer-preservation-result.json")
before = read("preservation-before.json")
evidence = read("source-evidence.json")
report = OUT / "AUDIT_V1_UI_DNA_VARIANTS_AND_CONTROLLED_DIVERSITY_FOR_V2_REPORT.md"
assert not preservation["protectedChanges"] and preservation["gitUnchanged"]
assert customers["status"] == "PASS"
result = {
    "task": "AUDIT_V1_UI_DNA_VARIANTS_AND_CONTROLLED_DIVERSITY_FOR_V2",
    "status": "AUDIT_COMPLETE_DESIGN_ONLY",
    "repository": str(ROOT),
    "git": before["git"],
    "preservationStatus": "PASS",
    "protectedRepositoryIdentities": len(before["files"]),
    "protectedChanges": [],
    "externalCustomerFrontendsUnchanged": True,
    "frameworkChanges": 0,
    "rootFrontendChanges": 0,
    "factoryV2Changes": 0,
    "customerSourceChanges": 0,
    "priorEvidenceChanges": 0,
    "providerInvocations": 0,
    "builderInvocations": 0,
    "fixerInvocations": 0,
    "finisherInvocations": 0,
    "customerGenerations": 0,
    "customerBenchmarks": 0,
    "freshTestOrBuildRuns": 0,
    "runtimeTransitions": 0,
    "persistedHistoricalDnaArtifact": True,
    "plannedDnaAutomaticallyConsumedByCopiedFrontend": False,
    "historicalDnaPreventedCustomerCloning": "NOT_PROVEN",
    "allHistoricalVariantsGoldenQuality": "NOT_PROVEN",
    "permanentSidebarVariantImplemented": False,
    "stage5EvaluatorProviderCalls": 0,
    "stage5GeneratesOrSelectsDna": False,
    "stage5EditsCustomerSource": False,
    "customerDomainsInspected": list(evidence["customerComparisons"]),
    "existingScreenshotsViewed": len(evidence["screenshotsViewed"]),
    "newScreenshotsGenerated": 0,
    "selectedMigrationOption": "B_SMALL_HISTORICAL_SUBSET_WITH_RUNNABLE_VARIANTS",
    "nextImplementationExperiment": "IMPLEMENT_FACTORY_V2_CONTROLLED_UI_PROFILES_V1",
    "proposedProfileCount": 2,
    "proposedExtraSelectionProviderCalls": 0,
    "recommendationImplemented": False,
    "report": str(report),
    "reportSha256": hashlib.sha256(report.read_bytes()).hexdigest(),
}
target = OUT / "machine-result.json"
assert not target.exists(), "Refusing to overwrite audit result"
target.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
