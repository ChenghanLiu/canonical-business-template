"""Operator-owned roots, resolved once before a run freezes its configuration."""

import os
from pathlib import Path


def configured_root(name, default):
    value = os.environ.get(name, str(default))
    path = Path(value).expanduser()
    if not value.strip() or not path.is_absolute() or ".." in path.parts:
        raise ValueError(name + " must be a nonempty absolute path without traversal")
    resolved = path.resolve()
    if resolved == Path(resolved.anchor) or resolved == Path.home().resolve():
        raise ValueError(name + " must be a dedicated workspace root")
    return resolved


CUSTOMER_ROOT = configured_root("BLACKBOX_CUSTOMER_ROOT", Path.home() / "Developer/canonical-workflow-blackbox-customers")
DELIVERY_ROOT = configured_root("BLACKBOX_DELIVERY_ROOT", Path.home() / "Developer/canonical-workflow-blackbox-deliveries")
RESTORE_ROOT = configured_root("BLACKBOX_RESTORE_ROOT", Path.home() / "Developer/canonical-workflow-blackbox-delivery-verification")
FORBIDDEN_DESKTOP_REPO = Path.home() / "Desktop/canonical-business-template"


def customer_root_safe():
    framework = Path(__file__).resolve().parents[2]
    forbidden = FORBIDDEN_DESKTOP_REPO.resolve()
    return not any(CUSTOMER_ROOT == other or CUSTOMER_ROOT in other.parents or other in CUSTOMER_ROOT.parents
                   for other in (framework, forbidden))
