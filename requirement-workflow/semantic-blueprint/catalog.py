"""Template/module catalog support for Semantic Blueprint V1."""

from pathlib import Path

from yaml_io import read_structured


CATALOG_FORMAT_VERSION = "1"
GENERIC_UI_MODULES = [
    {
        "moduleId": "DATA_TABLE",
        "moduleType": "UI",
        "capabilitiesProvided": ["TABLE_FILTER", "SEARCH", "LIST_VIEW"],
        "supportedPagePatterns": ["LIST_PAGE"],
        "supportedEntityPatterns": ["CRUD_ENTITY"],
        "supportedWorkflowPatterns": [],
        "supportedUiPatterns": ["DATA_TABLE", "TABLE_FILTER"],
        "requiredInputs": ["entity"],
        "optionalInputs": ["filters", "actions"],
        "dependencies": [],
        "conflicts": [],
        "extensionPoints": ["columns", "rowActions", "filters"],
        "validationHooks": ["P6_ACCESSIBILITY_BASIC"],
    },
    {
        "moduleId": "FORM",
        "moduleType": "UI",
        "capabilitiesProvided": ["CREATE_FORM", "EDIT_FORM"],
        "supportedPagePatterns": ["FORM_PAGE", "DRAWER_FORM"],
        "supportedEntityPatterns": ["CRUD_ENTITY"],
        "supportedWorkflowPatterns": ["STATUS_WORKFLOW"],
        "supportedUiPatterns": ["FORM"],
        "requiredInputs": ["fields"],
        "optionalInputs": ["validationRules", "workflowActions"],
        "dependencies": [],
        "conflicts": [],
        "extensionPoints": ["fieldWidgets", "validationMessages"],
        "validationHooks": ["P5_SOURCE_VALIDATION", "P6_ACCESSIBILITY_BASIC"],
    },
    {
        "moduleId": "WORKFLOW_STEPPER",
        "moduleType": "UI",
        "capabilitiesProvided": ["STATE_TRANSITION_VIEW", "WORKFLOW_PROGRESS"],
        "supportedPagePatterns": ["DETAIL_PAGE"],
        "supportedEntityPatterns": [],
        "supportedWorkflowPatterns": ["STATUS_WORKFLOW", "APPROVAL_FLOW"],
        "supportedUiPatterns": ["WORKFLOW_STEPPER"],
        "requiredInputs": ["workflow"],
        "optionalInputs": ["guards", "effects"],
        "dependencies": [],
        "conflicts": [],
        "extensionPoints": ["stateLabels", "transitionActions"],
        "validationHooks": ["P5_WORKFLOW_EVIDENCE", "P6_ROUTE_RENDER"],
    },
    {
        "moduleId": "DASHBOARD_METRIC",
        "moduleType": "UI",
        "capabilitiesProvided": ["KPI_CARD", "CHART"],
        "supportedPagePatterns": ["DASHBOARD"],
        "supportedEntityPatterns": [],
        "supportedWorkflowPatterns": [],
        "supportedUiPatterns": ["KPI_CARD", "CHART"],
        "requiredInputs": ["metric"],
        "optionalInputs": ["trend", "roleScope"],
        "dependencies": [],
        "conflicts": [],
        "extensionPoints": ["metricProvider", "chartType"],
        "validationHooks": ["P6_CHART_RENDERING"],
    },
]


def repo_root(start=None):
    path = Path(start or __file__).resolve()
    for parent in [path] + list(path.parents):
        if (parent / "requirement-workflow").exists():
            return parent
    return Path.cwd()


def build_catalog(root=None, extra_entries=None):
    root = Path(root or repo_root())
    source = root / "requirement-workflow" / "knowledge" / "canonical-module-capabilities.yaml"
    data = read_structured(source)
    entries = []
    for module in data.get("modules", []):
        module_id = module.get("id")
        actions = module.get("typicalActions") or []
        entries.append(
            {
                "moduleId": module_id,
                "templateFamilyId": module_id,
                "moduleType": "CANONICAL_MODULE",
                "capabilitiesProvided": generic_capabilities(module),
                "supportedPagePatterns": page_patterns(module_id, actions),
                "supportedEntityPatterns": entity_patterns(module_id, actions),
                "supportedWorkflowPatterns": workflow_patterns(module_id, actions),
                "supportedUiPatterns": ui_patterns(module_id, actions),
                "requiredInputs": ["capability"],
                "optionalInputs": ["entities", "roles", "workflows", "navigation", "media"],
                "dependencies": module.get("dependencies") or [],
                "conflicts": [],
                "extensionPoints": [module.get("extensionSuitability", "")],
                "validationHooks": validation_hooks(module_id),
                "source": str(source),
            }
        )
    entries.extend(GENERIC_UI_MODULES)
    if extra_entries:
        entries.extend(extra_entries)
    return {
        "catalogFormatVersion": CATALOG_FORMAT_VERSION,
        "source": str(source),
        "entries": entries,
        "entryCount": len(entries),
        "domainNeutralPolicy": "Entries describe reusable capability/UI/template patterns, not customer benchmark nouns.",
    }


def generic_capabilities(module):
    actions = set(module.get("typicalActions") or [])
    values = []
    if {"CREATE", "UPDATE", "DELETE"} & actions:
        values.append("CRUD_ENTITY")
    if {"APPROVE", "REJECT", "ACTIVATE", "COMPLETE", "CANCEL", "START", "ASSIGN"} & actions:
        values.append("STATUS_WORKFLOW")
    if {"UPLOAD", "SET_COVER", "PREVIEW", "REPLACE"} & actions:
        values.append("FILE_UPLOAD")
    if "VIEW" in actions or "LIST_OWN" in actions:
        values.append("READ_VIEW")
    if not values:
        values.append("MODULE_CAPABILITY")
    return sorted(set(values))


def page_patterns(module_id, actions):
    patterns = ["LIST_PAGE", "DETAIL_PAGE"]
    if {"CREATE", "UPDATE", "UPLOAD"} & set(actions):
        patterns.append("FORM_PAGE")
    if module_id == "DASHBOARD":
        patterns = ["DASHBOARD"]
    return patterns


def entity_patterns(module_id, actions):
    if {"CREATE", "UPDATE", "DELETE", "UPLOAD"} & set(actions):
        return ["CRUD_ENTITY"]
    return []


def workflow_patterns(module_id, actions):
    if {"APPROVE", "REJECT", "ACTIVATE", "COMPLETE", "CANCEL", "START", "ASSIGN"} & set(actions):
        return ["STATUS_WORKFLOW"]
    return []


def ui_patterns(module_id, actions):
    patterns = ["DATA_TABLE"]
    if {"CREATE", "UPDATE", "UPLOAD"} & set(actions):
        patterns.append("FORM")
    if module_id == "DASHBOARD":
        patterns.append("DASHBOARD_METRIC")
    return sorted(set(patterns))


def validation_hooks(module_id):
    hooks = ["P5_SOURCE_VALIDATION"]
    if module_id in {"MEDIA", "DASHBOARD"}:
        hooks.append("P6_BROWSER_QA")
    return hooks


def catalog_ids(catalog):
    return {entry.get("moduleId") for entry in catalog.get("entries", []) if entry.get("moduleId")}
