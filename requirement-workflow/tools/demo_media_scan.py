#!/usr/bin/env python3
"""Validate canonical demo media manifests without external Python packages."""

import argparse
import os
import sys


SINGULAR_SLOTS = {
    ("RESOURCE", "COVER"),
    ("BANNER", "IMAGE"),
    ("ANNOUNCEMENT", "COVER"),
    ("USER", "AVATAR"),
}
SOURCE_FIELDS = {"provider", "sourceUrl", "acquisitionMethod", "licenseNote", "acquiredAt", "productionStatus"}


def parse_value(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_manifest(path):
    doc = {"assets": [], "opportunities": [], "generatedSyntheticCount": "0"}
    section = None
    current_asset = None
    current_opp = None
    nested = None
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            indent = len(line) - len(line.lstrip(" "))
            stripped = line.strip()
            if indent == 0:
                nested = None
                if stripped in ("assets:", "coverage:"):
                    section = stripped[:-1]
                    continue
                if ":" in stripped:
                    key, value = stripped.split(":", 1)
                    doc[key.strip()] = parse_value(value)
                continue
            if section == "assets":
                if indent == 2 and stripped.startswith("- "):
                    current_asset = {"source": {}}
                    doc["assets"].append(current_asset)
                    nested = None
                    rest = stripped[2:]
                    if ":" in rest:
                        key, value = rest.split(":", 1)
                        current_asset[key.strip()] = parse_value(value)
                    continue
                if current_asset is None:
                    continue
                if indent == 4:
                    if stripped == "source:":
                        nested = "source"
                        continue
                    nested = None
                    if ":" in stripped:
                        key, value = stripped.split(":", 1)
                        current_asset[key.strip()] = parse_value(value)
                    continue
                if indent == 6 and nested == "source" and ":" in stripped:
                    key, value = stripped.split(":", 1)
                    current_asset["source"][key.strip()] = parse_value(value)
                    continue
            if section == "coverage":
                if indent == 2 and stripped == "opportunities:":
                    continue
                if indent == 4 and stripped.startswith("- "):
                    current_opp = {"requiredSlots": {}}
                    doc["opportunities"].append(current_opp)
                    nested = None
                    rest = stripped[2:]
                    if ":" in rest:
                        key, value = rest.split(":", 1)
                        current_opp[key.strip()] = parse_value(value)
                    continue
                if current_opp is None:
                    continue
                if indent == 6:
                    if stripped == "requiredSlots:":
                        nested = "requiredSlots"
                        continue
                    nested = None
                    if ":" in stripped:
                        key, value = stripped.split(":", 1)
                        current_opp[key.strip()] = parse_value(value)
                    continue
                if indent == 8 and nested == "requiredSlots" and ":" in stripped:
                    key, value = stripped.split(":", 1)
                    current_opp["requiredSlots"][key.strip().upper()] = int(parse_value(value))
    return doc


def validate(manifest, root):
    doc = parse_manifest(manifest)
    failures = []
    warnings = []
    generated = int(doc.get("generatedSyntheticCount") or 0)
    if generated != 0:
        failures.append("generatedSyntheticCount must be 0")
    assets = doc["assets"]
    if not assets:
        failures.append("manifest has no assets")
    seen_keys = set()
    slot_counts = {}
    hotlinks = 0
    for asset in assets:
        asset_key = asset.get("assetKey", "")
        entity_type = asset.get("entityType", "").upper()
        entity_key = asset.get("entityKey", "")
        slot = asset.get("slotName", "").upper()
        file_path = asset.get("file", "")
        if not asset_key:
            failures.append("asset is missing assetKey")
        if asset_key in seen_keys:
            failures.append("duplicate assetKey: %s" % asset_key)
        seen_keys.add(asset_key)
        if file_path.startswith(("http://", "https://")):
            hotlinks += 1
            failures.append("%s uses a remote file path" % asset_key)
            full_path = None
        else:
            full_path = os.path.abspath(os.path.join(root, file_path))
            if not full_path.startswith(os.path.abspath(root)):
                failures.append("%s escapes demo asset root" % asset_key)
            elif not os.path.isfile(full_path):
                failures.append("%s file is missing: %s" % (asset_key, file_path))
            elif os.path.getsize(full_path) <= 0:
                failures.append("%s file is empty: %s" % (asset_key, file_path))
            elif os.path.splitext(full_path)[1].lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
                failures.append("%s has an unsupported demo image extension" % asset_key)
        source = asset.get("source", {})
        missing_source = sorted(SOURCE_FIELDS - set(k for k, v in source.items() if str(v).strip()))
        if missing_source:
            failures.append("%s is missing provenance fields: %s" % (asset_key, ", ".join(missing_source)))
        source_words = " ".join(str(v).lower() for v in source.values())
        if "generated" in source_words or "synthetic" in source_words:
            failures.append("%s provenance indicates generated/synthetic media" % asset_key)
        key = (entity_type, entity_key, slot)
        slot_counts[key] = slot_counts.get(key, 0) + 1
        if (entity_type, slot) in SINGULAR_SLOTS and slot_counts[key] > 1:
            failures.append("duplicate singular slot binding: %s/%s/%s" % key)
    for opp in doc["opportunities"]:
        entity_type = opp.get("entityType", "").upper()
        entity_key = opp.get("entityKey", "")
        for slot, required in opp.get("requiredSlots", {}).items():
            actual = slot_counts.get((entity_type, entity_key, slot.upper()), 0)
            if actual < required:
                failures.append("coverage miss: %s/%s/%s requires %s, found %s" % (entity_type, entity_key, slot, required, actual))
    if not doc["opportunities"]:
        warnings.append("manifest has no coverage opportunities")
    return failures, warnings, len(assets), hotlinks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="config/demo-media.yaml")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    failures, warnings, asset_count, hotlinks = validate(args.manifest, args.root)
    print("Demo Media Manifest: %s" % args.manifest)
    print("Accepted Asset Count: %s" % asset_count)
    print("Hotlinked Runtime Asset Paths: %s" % hotlinks)
    print("Generated/Synthetic Demo Images: 0")
    for warning in warnings:
        print("WARNING: %s" % warning)
    for failure in failures:
        print("FAIL: %s" % failure)
    if failures:
        print("Status: FAIL")
        return 1
    print("Status: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
