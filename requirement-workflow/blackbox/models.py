"""Business-oriented Acceptance Plan models for Black-Box Agentic V1."""

from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Union

from evidence import EVIDENCE_MODALITIES, EVIDENCE_STRENGTHS


ACCEPTANCE_PLAN_VERSION = "black-box-acceptance-plan-v1"
STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
EVIDENCE_REQUIREMENTS = EVIDENCE_MODALITIES | EVIDENCE_STRENGTHS
CRITICALITIES = {"REQUIRED", "OPTIONAL", "DOCUMENTARY"}
FORBIDDEN_PLAN_FIELDS = {
    "responsePath",
    "collectionPath",
    "controllerPath",
    "sourceFile",
    "runtimeRoleEnum",
    "javaClassName",
    "dtoName",
    "frontendComponent",
    "databaseTable",
}


@dataclass
class SourceProvenance:
    sourceDocument: str
    section: str
    lineStart: int
    lineEnd: int
    textHash: str


@dataclass
class SourceRequirement:
    requirementId: str
    text: str
    classification: str
    provenance: SourceProvenance
    resolvedText: str = ""
    resolutionIds: List[str] = field(default_factory=list)


@dataclass
class AcceptanceObligation:
    obligationId: str
    sourceRequirementIds: List[str]
    title: str
    actor: Optional[Union[str, dict]]
    preconditions: List[str]
    action: str
    expectedResult: str
    evidenceRequirements: List[str]
    criticality: str = "REQUIRED"
    negativeCase: bool = False
    negativeCaseType: str = ""
    sideEffects: List[str] = field(default_factory=list)
    ambiguityRefs: List[str] = field(default_factory=list)
    observableBehavior: dict = field(default_factory=dict)
    sourceQuote: str = ""
    sourceQuotes: Dict[str, str] = field(default_factory=dict)
    semanticKey: str = ""
    resolutionIds: List[str] = field(default_factory=list)


@dataclass
class Ambiguity:
    ambiguityId: str
    sourceRequirementId: str
    issue: str
    impact: str
    blocking: bool = False
    sourceQuote: str = ""


def to_plain(value):
    if hasattr(value, "__dataclass_fields__"):
        return asdict(value)
    if isinstance(value, list):
        return [to_plain(item) for item in value]
    if isinstance(value, dict):
        return {key: to_plain(item) for key, item in value.items()}
    return value


def empty_summary() -> Dict[str, int]:
    return {
        "sourceRequirementCount": 0,
        "requiredSourceRequirementCount": 0,
        "acceptanceObligationCount": 0,
        "negativeObligationCount": 0,
        "backendApiEvidenceCount": 0,
        "browserEvidenceCount": 0,
        "persistenceEvidenceCount": 0,
        "authorizationEvidenceCount": 0,
        "visualEvidenceCount": 0,
        "unaccountedRequiredRequirementCount": 0,
        "ambiguityCount": 0,
    }
