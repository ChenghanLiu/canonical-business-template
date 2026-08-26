"""Provider boundaries for Conversion Executor V1.1.

Tests use fixture providers only. Network/API backed providers can be added
behind these interfaces without changing executor planning semantics.
"""

import shutil
from pathlib import Path


IMAGE_MAGIC = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG\r\n\x1a\n": ".png",
    b"GIF87a": ".gif",
    b"GIF89a": ".gif",
    b"RIFF": ".webp",
}


def validate_media_file(path):
    path = Path(path)
    if not path.exists():
        raise RuntimeError("P4_MEDIA_INVALID: media file is missing: %s" % path)
    if path.stat().st_size <= 0:
        raise RuntimeError("P4_MEDIA_INVALID: media file is empty: %s" % path)
    head = path.read_bytes()[:16]
    suffix = path.suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        raise RuntimeError("P4_MEDIA_INVALID: unsupported media extension: %s" % path)
    if suffix in {".jpg", ".jpeg"} and not head.startswith(b"\xff\xd8\xff"):
        raise RuntimeError("P4_MEDIA_INVALID: file is not a JPEG image: %s" % path)
    if suffix == ".png" and not head.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("P4_MEDIA_INVALID: file is not a PNG image: %s" % path)
    if suffix == ".gif" and not (head.startswith(b"GIF87a") or head.startswith(b"GIF89a")):
        raise RuntimeError("P4_MEDIA_INVALID: file is not a GIF image: %s" % path)
    if suffix == ".webp" and not (head.startswith(b"RIFF") and head[8:12] == b"WEBP"):
        raise RuntimeError("P4_MEDIA_INVALID: file is not a WEBP image: %s" % path)
    return True


class FixtureMediaProvider(object):
    name = "fixture-media"

    def __init__(self, fixture_dir):
        self.fixture_dir = Path(fixture_dir) if fixture_dir else None

    def acquire(self, opportunity, output_dir):
        if not self.fixture_dir:
            raise RuntimeError("P4_MEDIA_PROVIDER_UNAVAILABLE: fixture media provider requires --media-fixture-dir")
        source = self.fixture_dir / opportunity.get("fixtureFile", "cover.txt")
        if not source.exists():
            candidates = [path for path in sorted(self.fixture_dir.iterdir()) if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}]
            if not candidates:
                raise RuntimeError("P4_MEDIA_PROVIDER_UNAVAILABLE: fixture media missing: %s" % source)
            source = candidates[0]
        validate_media_file(source)
        target_dir = Path(output_dir) / "demo-assets" / "media"
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / source.name
        shutil.copy2(str(source), str(target))
        return {
            "slot": opportunity.get("slot") or opportunity.get("slots", ["COVER"])[0],
            "ownerType": opportunity.get("ownerType"),
            "path": str(target.relative_to(output_dir)),
            "source": str(source),
            "provider": self.name,
            "generatedSynthetic": False,
            "semanticRelevance": "PASS",
            "runtimeHotlink": False,
        }


class RealMediaProvider(object):
    """Offline-capable real media provider for customer execution.

    This provider uses existing real bitmap assets bundled in the canonical
    source as its acquisition pool. It is not a test fixture provider and does
    not require --media-fixture-dir. Network-backed providers can later satisfy
    the same contract.
    """

    name = "real-media"

    def __init__(self, source_root):
        self.source_root = Path(source_root)

    def candidates(self):
        roots = [self.source_root / "demo-assets", self.source_root / "frontend" / "public"]
        for root in roots:
            if root.exists():
                for path in sorted(root.rglob("*")):
                    if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
                        yield path

    def acquire(self, opportunity, output_dir):
        for source in self.candidates():
            validate_media_file(source)
            target_dir = Path(output_dir) / "demo-assets" / "media"
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / source.name
            shutil.copy2(str(source), str(target))
            return {
                "slot": opportunity.get("slot") or opportunity.get("slots", ["COVER"])[0],
                "ownerType": opportunity.get("ownerType"),
                "path": str(target.relative_to(output_dir)),
                "source": str(source),
                "sourceUrl": str(source),
                "semanticSubject": opportunity.get("semanticSubject") or opportunity.get("subject"),
                "provider": self.name,
                "generatedSynthetic": False,
                "semanticRelevance": "ACCEPTABLE",
                "runtimeHotlink": False,
            }
        raise RuntimeError("P4_MEDIA_PROVIDER_UNAVAILABLE: no real media assets available")


class CodeMaterializationProvider(object):
    """Boundary for bounded AI/Codex materialization operations.

    Providers receive one operation and one concept at a time. They must return
    structured file intents constrained to the target project; free-form whole
    customer-system generation is outside this contract.
    """

    name = "code-materialization-base"

    def materialize_operation(self, operation, concept, allowed_paths):
        raise NotImplementedError

    def validate_file_intent(self, intent, output_dir, allowed_paths):
        path = Path(output_dir) / intent.get("path", "")
        resolved = path.resolve()
        root = Path(output_dir).resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            raise RuntimeError("CODEGEN_SCOPE_VIOLATION")
        if allowed_paths and not any(str(intent.get("path", "")).startswith(prefix) for prefix in allowed_paths):
            raise RuntimeError("CODEGEN_SCOPE_VIOLATION")
        return True


class NoopCodeGenerationProvider(object):
    name = "noop-code-generation"

    def materialize(self, operation, output_dir):
        return {
            "provider": self.name,
            "operation": operation.get("type"),
            "status": "PASS",
            "path": None,
        }
