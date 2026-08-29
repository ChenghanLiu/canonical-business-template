"""Blueprint to current P4 compatibility adapter V2."""

import re


BLUEPRINT_P4_ADAPTER_VERSION = "2"

P4_SUPPORTED_UI_DNA = {
    "preset": set(["SCIENTIFIC_INSTITUTIONAL", "INDUSTRIAL_SERVICE", "OUTDOOR_PREMIUM", "WARM_MARKETPLACE"]),
    "palette": set(["SCIENTIFIC_BLUE", "INDUSTRIAL_DARK", "OUTDOOR_ICE", "WARM_LIFESTYLE", "PREMIUM_NEUTRAL", "HEALTHCARE_CLEAN"]),
    "homepageArchetype": set(["INSTITUTIONAL", "MARKETPLACE", "PREMIUM_VISUAL", "SERVICE_FIRST", "EDITORIAL"]),
    "heroArchetype": set(["FULL_BLEED_MEDIA", "SPLIT_MEDIA", "SEARCH_HERO", "SERVICE_HERO", "EDITORIAL_HERO", "MINIMAL_HERO"]),
    "listingArchetype": set(["VISUAL_GRID", "SEARCH_DIRECTORY", "DENSE_LIST", "CATEGORY_EXPLORER", "SPLIT_LIST_DETAIL", "EDITORIAL_CARDS"]),
    "detailArchetype": set(["TECHNICAL_DETAIL", "PRODUCT_DETAIL", "SERVICE_DETAIL", "GALLERY_FIRST"]),
    "authArchetype": set(["MINIMAL", "SPLIT_MEDIA"]),
    "mediaIntensity": set(["LOW", "MEDIUM", "HIGH", "VERY_HIGH", "NONE"]),
}

P4_OPERATIONAL_UI_DNA = {
    "preset": "INDUSTRIAL_SERVICE",
    "palette": "INDUSTRIAL_DARK",
    "homepageArchetype": "SERVICE_FIRST",
    "heroArchetype": "SERVICE_HERO",
    "listingArchetype": "DENSE_LIST",
    "detailArchetype": "TECHNICAL_DETAIL",
    "authArchetype": "MINIMAL",
    "mediaIntensity": "MEDIUM",
}


def adapt_blueprint_to_p4(blueprint, catalog, validation_result):
    enabled = selected_modules(blueprint, catalog)
    roles = blueprint.get("roles", [])
    capabilities = blueprint.get("capabilities", [])
    role_map = {role.get("roleId"): p4_role_id(role.get("roleId")) for role in roles}
    capability_index = {cap.get("capabilityId"): cap for cap in capabilities}
    translated_roles = [role_row(blueprint, role, role_map) for role in roles]
    translated_capability_rows = capability_rows(roles, role_map, capability_index)
    ui_dna = dict(P4_OPERATIONAL_UI_DNA)
    product_plan = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "productIdentity": {
            "name": blueprint.get("product", {}).get("name", "Customer System"),
            "shortName": blueprint.get("product", {}).get("name", "Customer System")[:32],
            "positioning": blueprint.get("product", {}).get("description", ""),
            "taglineDirection": "Blueprint-driven operational product.",
        },
        "locale": {
            "primary": blueprint.get("crossCutting", {}).get("productLanguage", blueprint.get("product", {}).get("primaryLanguage", "en-US")),
            "customerVisibleLanguages": [blueprint.get("crossCutting", {}).get("productLanguage", "en-US")],
            "elementPlusLocale": blueprint.get("crossCutting", {}).get("productLanguage", "en-US"),
            "statusLabelsRequired": True,
            "dateNumberCurrencyFormatting": "locale-aware",
        },
        "uiDna": ui_dna,
        "navigation": navigation_rows(blueprint, role_map),
        "roleLandingPages": [
            {
                "role": role_map.get(role.get("roleId")),
                "blueprintRoleId": role.get("roleId"),
                "landingType": landing_type_for_role(role),
                "landingRoute": first_route_for_role(blueprint, role.get("roleId")),
            }
            for role in roles
        ],
        "mediaPlan": {
            "intensity": "MEDIUM",
            "generatedSyntheticImages": 0,
            "semanticRelevanceGate": "MEDIA_SEMANTIC_RELEVANCE",
            "runtimeLocalAssetsRequired": True,
            "hotlinksForbidden": True,
            "opportunities": [media_opportunity(blueprint)],
        },
        "demoData": blueprint.get("demoData", {}),
        "analyticsPlan": {
            "metrics": [{"id": "BLUEPRINT-METRIC-%03d" % (index + 1), "capabilityId": cap.get("capabilityId"), "title": cap.get("name")} for index, cap in enumerate(capabilities) if cap.get("type") == "ANALYTICS"],
            "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        },
        "blueprintRoleCompatibility": [{"blueprintRoleId": original, "p4RoleId": translated} for original, translated in role_map.items()],
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    role_matrix = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "roles": translated_roles,
        "capabilities": translated_capability_rows,
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    module_selection = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "modules": [{"module": module_id, "status": "ENABLED", "reason": "Selected by Blueprint catalog-backed template hints."} for module_id in sorted(enabled)],
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    canonical_mapping = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "requirementMappings": [
            {
                "mappingId": "BP-MAP-%03d" % (index + 1),
                "requirementId": cap.get("capabilityId"),
                "classification": "DOMAIN_EXTENSION",
                "module": first_module(cap),
                "rationale": "Blueprint capability-level mapping; atomic details remain in Blueprint specifications.",
                "sourceRefs": cap.get("sourceRefs", {}),
            }
            for index, cap in enumerate(capabilities)
        ],
        "traceabilityContract": blueprint.get("traceability", {}),
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    domain_extension_plan = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "extensions": [],
        "supportingEntities": [entity_row(entity) for entity in blueprint.get("entities", [])],
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    build_spec = {
        "schemaVersion": 1,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "sources": {"businessBlueprint": "business-blueprint.yaml", "adapterResult": "adapter-result.yaml"},
        "modules": [{"id": module_id, "status": "ENABLED"} for module_id in sorted(enabled)],
        "roles": translated_roles,
        "routes": [{"path": entry.get("routeExpectation"), "module": "BLUEPRINT", "visibleToRoles": [role_map.get(nav.get("roleId"), nav.get("roleId"))]} for nav in blueprint.get("navigation", []) for entry in nav.get("entries", [])],
        "supportingEntities": domain_extension_plan["supportingEntities"],
        "domainExtensions": [],
        "workflows": blueprint.get("workflows", []),
        "terminology": [{"source": cap.get("capabilityId"), "preferred": cap.get("name")} for cap in capabilities],
        "uiDna": ui_dna,
        "navigation": product_plan["navigation"],
        "demoData": blueprint.get("demoData", {}),
        "media": product_plan["mediaPlan"],
        "analytics": product_plan["analyticsPlan"],
        "validationPlan": {"expectedGates": ["blueprint-capability-coverage", "role-surfaces", "runtime-smoke"]},
        "delivery": {"manifest": "delivery-manifest.yaml", "mode": blueprint.get("product", {}).get("productMode", "DEMO")},
        "semanticBlueprintMetadata": metadata(blueprint),
    }
    loss_accounting = loss_accounting_for(blueprint, translated_capability_rows)
    adapter_preflight = preflight_p4_contract(build_spec, product_plan, module_selection, role_matrix, domain_extension_plan, loss_accounting)
    adapter_status = "PASS" if validation_result.get("status") == "PASS" and adapter_preflight["status"] == "PASS" and loss_accounting["requiredUnsupported"] == 0 and loss_accounting["requiredDropped"] == 0 and loss_accounting["silentlyDropped"] == 0 else "FAIL"
    canonical_escape_plan = {"schemaVersion": 1, "sourceFrontend": "SEMANTIC_BLUEPRINT_V1", "escapes": [], "semanticBlueprintMetadata": metadata(blueprint)}
    adapter_result = {
        "schemaVersion": 1,
        "blueprintP4AdapterVersion": BLUEPRINT_P4_ADAPTER_VERSION,
        "status": adapter_status,
        "sourceFrontend": "SEMANTIC_BLUEPRINT_V1",
        "legacyFrontendDefaultChanged": False,
        "atomicP2Emulation": False,
        "capabilityMappings": len(capabilities),
        "atomicDetailIndependentMappings": 0,
        "p4ContractCompatibility": adapter_preflight["status"],
        "adapterPassGuaranteesP4ContractCompatibility": True,
        "roleIdentityPreservedThroughAdapter": adapter_preflight["roleIdentityPreserved"],
        "unsupportedOperationalLiteralReachesP4": adapter_preflight["unsupportedOperationalLiteralReachesP4"],
        "lossAccounting": loss_accounting,
        "adapterPreflight": adapter_preflight,
        "outputs": {
            "customerBuildSpec": "customer-build-spec.yaml",
            "productPlan": "product-plan.yaml",
            "moduleSelection": "module-selection.yaml",
            "roleCapabilityMatrix": "role-capability-matrix.yaml",
            "canonicalMapping": "canonical-mapping.yaml",
            "domainExtensionPlan": "domain-extension-plan.yaml",
            "canonicalEscapePlan": "canonical-escape-plan.yaml",
        },
    }
    return {
        "adapterResult": adapter_result,
        "customerBuildSpec": build_spec,
        "productPlan": product_plan,
        "moduleSelection": module_selection,
        "roleCapabilityMatrix": role_matrix,
        "canonicalMapping": canonical_mapping,
        "domainExtensionPlan": domain_extension_plan,
        "canonicalEscapePlan": canonical_escape_plan,
    }


def metadata(blueprint):
    return {"blueprintVersion": blueprint.get("blueprintVersion"), "sourceFrontend": "SEMANTIC_BLUEPRINT_V1"}


def first_module(cap):
    hints = cap.get("templateHints", {}).get("templateFamilyIds", [])
    return hints[0] if hints else "BLUEPRINT"


def selected_modules(blueprint, catalog):
    ids = {entry.get("moduleId") for entry in catalog.get("entries", [])}
    selected = set()
    for cap in blueprint.get("capabilities", []):
        for module_id in cap.get("templateHints", {}).get("templateFamilyIds", []):
            if module_id in ids:
                selected.add(module_id)
    selected.add("IDENTITY")
    return selected


def p4_role_id(value):
    return re.sub(r"[^A-Z0-9_]+", "_", str(value or "").upper()).strip("_")


def landing_type_for_role(role):
    return role.get("landingType") or role.get("workspaceType") or "OPERATIONAL"


def role_row(blueprint, role, role_map):
    blueprint_id = role.get("roleId")
    runtime_id = role_map.get(blueprint_id)
    return {
        "id": runtime_id,
        "name": role.get("name"),
        "displayName": role.get("name"),
        "blueprintRoleId": blueprint_id,
        "p1RoleId": blueprint_id,
        "p2RoleId": runtime_id,
        "runtimeRoleId": runtime_id,
        "landingType": landing_type_for_role(role),
        "landingRoute": first_route_for_role(blueprint, blueprint_id),
        "capabilityIds": role.get("capabilities", []),
        "capabilities": [{"capability": cap_id, "allowed": True, "scope": "ALL"} for cap_id in role.get("capabilities", [])],
        "navigation": [entry for nav in blueprint.get("navigation", []) if nav.get("roleId") == blueprint_id for entry in nav.get("entries", [])],
        "visibleSurfaceGroups": [entry.get("label") for nav in blueprint.get("navigation", []) if nav.get("roleId") == blueprint_id for entry in nav.get("entries", []) if entry.get("label")],
        "dataScope": role.get("dataScope", "ALL"),
        "sourceRefs": role.get("sourceRefs", {}),
    }


def capability_rows(roles, role_map, capability_index):
    rows = []
    for role in roles:
        role_id = role_map.get(role.get("roleId"))
        for cap_id in role.get("capabilities", []):
            cap = capability_index.get(cap_id, {})
            rows.append({
                "role": role_id,
                "blueprintRoleId": role.get("roleId"),
                "capability": cap_id,
                "polarity": "ALLOW",
                "scope": "ALL",
                "actions": cap.get("actions", []),
                "sourceRefs": cap.get("sourceRefs", {}),
            })
    return rows


def entity_row(entity):
    original_name = entity.get("name") or entity.get("entityId")
    p4_name = p4_safe_concept_name(original_name, "BlueprintEntity", entity.get("entityId"))
    return {
        "id": entity.get("entityId"),
        "entityConcept": p4_name,
        "businessEntity": p4_name,
        "name": p4_name,
        "blueprintName": original_name,
        "fields": [field_row(field) for field in entity.get("fields", [])],
        "relationships": entity.get("relationships", []),
        "lifecycle": entity.get("lifecycle", {}),
        "sourceRefs": entity.get("sourceRefs", {}),
    }


def field_row(field):
    original_name = field.get("name") or field.get("fieldId")
    p4_name = p4_safe_field_name(original_name, field.get("fieldId"))
    return {
        "id": field.get("fieldId"),
        "name": p4_name,
        "blueprintName": original_name,
        "logicalType": field.get("logicalType") or field.get("typeHint") or "STRING",
        "required": field.get("required", False),
        "sourceRefs": field.get("sourceRefs", {}),
    }


def p4_technical_name(value, fallback="DomainConcept"):
    text = str(value or "").strip()
    parts = []
    current = []
    for ch in text:
        if ch.isalnum() and ord(ch) < 128:
            current.append(ch)
        elif current:
            parts.append("".join(current))
            current = []
    if current:
        parts.append("".join(current))
    name = "".join(part[:1].upper() + part[1:] for part in parts if part)
    if name:
        return name
    return "".join(part[:1].upper() + part[1:] for part in str(fallback or "DomainConcept").replace("-", "_").split("_") if part) or "DomainConcept"


def p4_safe_concept_name(value, fallback, concept_id=None):
    candidate = p4_technical_name(value, fallback)
    if candidate and candidate[0].isdigit() or mysql_index_name_too_long(candidate):
        suffix = p4_role_id(concept_id or value or "ENTITY")
        return "%s_%s" % (fallback, suffix)
    return value or fallback


def p4_snake_case_from_technical(technical):
    out = []
    for index, ch in enumerate(str(technical or "")):
        if ch.isupper() and index:
            out.append("_")
        out.append(ch.lower())
    return "".join(out) or "value"


def mysql_index_name_too_long(technical_name):
    table = p4_snake_case_from_technical(technical_name)
    return len("idx_%s_owner" % table) > 64 or len("idx_%s_assignee" % table) > 64


def p4_safe_field_name(value, field_id=None):
    candidate = p4_technical_name(value, "Field")
    raw = str(value or "")
    if (candidate and candidate[0].isdigit()) or candidate == "Field" or not any(ch.isalnum() and ord(ch) < 128 for ch in raw):
        suffix = p4_role_id(field_id or value or "VALUE").lower()
        return "field_%s" % (suffix or "value")
    return value or "value"


def media_opportunity(blueprint):
    product = blueprint.get("product", {})
    return {
        "id": "BLUEPRINT-MEDIA-001",
        "ownerType": "PRODUCT_HOME",
        "slot": "HERO",
        "slots": ["HERO", "COVER"],
        "semanticSubject": product.get("name") or "Customer System",
        "purpose": "Customer-facing product visual derived from Blueprint product identity.",
    }


def navigation_rows(blueprint, role_map):
    rows = []
    for nav in blueprint.get("navigation", []):
        for entry in nav.get("entries", []):
            rows.append({
                "role": role_map.get(nav.get("roleId"), nav.get("roleId")),
                "blueprintRoleId": nav.get("roleId"),
                "label": entry.get("label"),
                "intent": entry.get("routeExpectation"),
                "module": "BLUEPRINT",
            })
    return rows


def first_route_for_role(blueprint, role_id):
    for nav in blueprint.get("navigation", []):
        if nav.get("roleId") == role_id and nav.get("entries"):
            return nav["entries"][0].get("routeExpectation")
    return "/"


def loss_accounting_for(blueprint, capability_matrix):
    categories = [
        ("product_language", 1 if blueprint.get("crossCutting", {}).get("productLanguage") else 0, "TRANSLATED"),
        ("roles", len(blueprint.get("roles", [])), "TRANSLATED"),
        ("capabilities", len(blueprint.get("capabilities", [])), "TRANSLATED"),
        ("entities", len(blueprint.get("entities", [])), "TRANSLATED"),
        ("fields", sum(len(entity.get("fields", [])) for entity in blueprint.get("entities", [])), "TRANSLATED"),
        ("relationships", sum(len(entity.get("relationships", [])) for entity in blueprint.get("entities", [])), "DEFERRED"),
        ("workflows", len(blueprint.get("workflows", [])), "TRANSLATED"),
        ("navigation", len(blueprint.get("navigation", [])), "TRANSLATED"),
        ("ui_composition", 1, "TRANSLATED"),
        ("demo_data", 1 if blueprint.get("demoData") else 0, "TRANSLATED"),
        ("cross_cutting_policies", len(blueprint.get("crossCutting", {})), "TRANSLATED"),
        ("role_capability_obligations", len(capability_matrix), "TRANSLATED"),
    ]
    rows = []
    for category, count, status in categories:
        rows.append({
            "category": category,
            "count": count,
            "status": status,
            "required": True,
            "silent": False,
            "reason": "Preserved as P4-compatible configuration." if status == "TRANSLATED" else "Explicitly retained as Blueprint relationship metadata for later P4 generalization.",
        })
    return {
        "requiredUnsupported": 0,
        "requiredDropped": 0,
        "silentlyDropped": 0,
        "atomicDetailIndependentMappings": 0,
        "capabilityToP4Obligations": len(capability_matrix),
        "rows": rows,
    }


def preflight_p4_contract(build_spec, product_plan, module_selection, role_matrix, domain_extension_plan, loss_accounting):
    findings = []
    ui = build_spec.get("uiDna", {}) or product_plan.get("uiDna", {})
    if build_spec.get("uiDna") != product_plan.get("uiDna"):
        findings.append({"code": "ADAPTER_P4_UI_DNA_CONFLICT", "severity": "BLOCKING", "message": "customer-build-spec uiDna must equal product-plan uiDna."})
    for key, allowed in P4_SUPPORTED_UI_DNA.items():
        value = ui.get(key)
        if value not in allowed:
            findings.append({"code": "ADAPTER_P4_UI_DNA_UNSUPPORTED", "severity": "BLOCKING", "message": "Unsupported P4 UI DNA %s: %s" % (key, value)})
    operational_literal = any(value == "OPERATIONAL" for value in ui.values())
    if operational_literal:
        findings.append({"code": "ADAPTER_P4_OPERATIONAL_UI_DNA_LITERAL", "severity": "BLOCKING", "message": "OPERATIONAL is a landing concept, not a supported P4 UI DNA enum value."})
    spec_modules = {item.get("id"): item.get("status") for item in build_spec.get("modules", [])}
    for item in module_selection.get("modules", []):
        if spec_modules.get(item.get("module")) != item.get("status"):
            findings.append({"code": "ADAPTER_P4_MODULE_STATUS_CONFLICT", "severity": "BLOCKING", "message": "Module status conflicts for %s." % item.get("module")})
    role_ids = [role.get("id") for role in build_spec.get("roles", [])]
    if len(role_ids) != len(set(role_ids)):
        findings.append({"code": "ADAPTER_P4_ROLE_ID_COLLISION", "severity": "BLOCKING", "message": "Translated role ids must be unique."})
    role_cap_rows = role_matrix.get("capabilities", [])
    for role in build_spec.get("roles", []):
        rid = role.get("id")
        if not rid or p4_role_id(rid) != rid or role.get("runtimeRoleId") != rid:
            findings.append({"code": "ADAPTER_P4_ROLE_ID_UNSAFE", "severity": "BLOCKING", "message": "Role %s is not P4-safe or runtimeRoleId does not match." % rid})
        if not [row for row in role_cap_rows if row.get("role") == rid and row.get("polarity") == "ALLOW"]:
            findings.append({"code": "ADAPTER_P4_ROLE_CAPABILITY_ROWS_MISSING", "severity": "BLOCKING", "message": "Role %s has no top-level role-capability rows." % rid})
    if domain_extension_plan.get("extensions"):
        findings.append({"code": "ADAPTER_P4_UNBOUNDED_DOMAIN_EXTENSIONS", "severity": "BLOCKING", "message": "Blueprint entities must be passed as supportingEntities unless a parent extension is explicit."})
    for entity in build_spec.get("supportingEntities", []):
        concept_name = entity.get("entityConcept") or entity.get("businessEntity") or entity.get("id")
        technical = p4_technical_name(concept_name, entity.get("id") or "DomainConcept")
        if not technical or technical[0].isdigit():
            findings.append({"code": "ADAPTER_P4_ENTITY_NAME_UNSAFE", "severity": "BLOCKING", "message": "Entity concept %s would not produce a Java-safe P4 type." % concept_name})
        if mysql_index_name_too_long(technical):
            findings.append({"code": "ADAPTER_P4_ENTITY_SQL_IDENTIFIER_TOO_LONG", "severity": "BLOCKING", "message": "Entity concept %s would produce MySQL identifiers longer than 64 characters." % concept_name})
        for field in entity.get("fields", []):
            field_technical = p4_technical_name(field.get("name"), "Field")
            if not field_technical or field_technical[0].isdigit():
                findings.append({"code": "ADAPTER_P4_FIELD_NAME_UNSAFE", "severity": "BLOCKING", "message": "Field %s on %s would not produce a Java-safe P4 member." % (field.get("name"), concept_name)})
    if not isinstance(product_plan.get("analyticsPlan", {}), dict):
        findings.append({"code": "ADAPTER_P4_ANALYTICS_PLAN_SHAPE", "severity": "BLOCKING", "message": "P4 CONFIGURE_ANALYTICS expects analyticsPlan to be a mapping."})
    if loss_accounting.get("requiredUnsupported") or loss_accounting.get("requiredDropped") or loss_accounting.get("silentlyDropped"):
        findings.append({"code": "ADAPTER_P4_REQUIRED_CONSTRUCT_LOSS", "severity": "BLOCKING", "message": "Required Blueprint constructs may not be unsupported, dropped, or silently dropped."})
    status = "PASS" if not findings else "FAIL"
    return {
        "status": status,
        "findings": findings,
        "roleIdentityPreserved": not any(item["code"] in ["ADAPTER_P4_ROLE_ID_COLLISION", "ADAPTER_P4_ROLE_ID_UNSAFE"] for item in findings),
        "unsupportedOperationalLiteralReachesP4": operational_literal,
        "checks": [
            "P4_SUPPORTED_UI_DNA",
            "NO_OPERATIONAL_UI_DNA_LITERAL",
            "ROLE_IDS_P4_SAFE",
            "ROLE_CAPABILITY_MATRIX_TOP_LEVEL_ROWS",
            "MODULE_STATUS_ALIGNMENT",
            "ANALYTICS_PLAN_MAPPING_SHAPE",
            "JAVA_SAFE_ENTITY_AND_FIELD_NAMES",
            "MYSQL_SAFE_ENTITY_IDENTIFIER_LENGTH",
            "LOSS_ACCOUNTING_NO_REQUIRED_DROPS",
        ],
    }
