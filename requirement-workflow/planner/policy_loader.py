"""Load P3-relevant policies and maintained enum values."""

from functools import lru_cache
from pathlib import Path

from yaml_io import read_structured


def repo_root():
    return Path(__file__).resolve().parents[2]


def _read_optional(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.exists() else ""


@lru_cache(maxsize=16)
def load_p3_policies(root_text=None):
    root = Path(root_text or repo_root()).resolve()
    paths = [
        root / "requirement-workflow" / "schemas" / "product-plan.schema.yaml",
        root / "requirement-workflow" / "schemas" / "customer-build-spec.schema.yaml",
        root / "UI_DNA.md",
        root / "UI_DNA_ACCEPTANCE.md",
        root / "LOCALIZATION_ACCEPTANCE.md",
        root / "DEMO_MEDIA.md",
        root / "EXECUTIVE_DASHBOARD_CHARTS.md",
        root / "requirement-workflow" / "DELIVERY_ARTIFACT_POLICY.md",
    ]
    return [{"id": path.name, "path": str(path), "text": _read_optional(path)} for path in paths]


def ui_dna_config(root=None):
    root = Path(root or repo_root())
    return read_structured(root / "config" / "ui-dna.yaml")


UI_ENUMS = {
    "presets": {"SCIENTIFIC_INSTITUTIONAL", "INDUSTRIAL_SERVICE", "OUTDOOR_PREMIUM", "WARM_MARKETPLACE"},
    "palettes": {"SCIENTIFIC_BLUE", "INDUSTRIAL_DARK", "OUTDOOR_ICE", "WARM_LIFESTYLE", "PREMIUM_NEUTRAL", "HEALTHCARE_CLEAN"},
    "homepage": {"INSTITUTIONAL", "MARKETPLACE", "PREMIUM_VISUAL", "SERVICE_FIRST", "EDITORIAL"},
    "hero": {"FULL_BLEED_MEDIA", "SPLIT_MEDIA", "SEARCH_HERO", "SERVICE_HERO", "EDITORIAL_HERO", "MINIMAL_HERO"},
    "listing": {"VISUAL_GRID", "SEARCH_DIRECTORY", "DENSE_LIST", "CATEGORY_EXPLORER", "SPLIT_LIST_DETAIL", "EDITORIAL_CARDS"},
    "detail": {"TECHNICAL_DETAIL", "PRODUCT_DETAIL", "SERVICE_DETAIL", "GALLERY_FIRST"},
    "auth": {"MINIMAL", "SPLIT_MEDIA"},
    "dashboard": {"EXECUTIVE", "OPERATIONAL", "PERSONAL_WORKSPACE", "ACCOUNT_CENTER"},
    "mediaIntensity": {"LOW", "MEDIUM", "HIGH", "VERY_HIGH", "NONE"},
    "sections": {"FEATURED_CATALOG", "CATEGORY_EXPLORER", "ANNOUNCEMENT_STRIP", "EDITORIAL_FEATURE", "MEDIA_FEATURE", "QUICK_ACTIONS", "TRUST_SIGNALS", "HOW_IT_WORKS", "POPULAR_ITEMS", "RECENT_ITEMS", "FEATURED_LOCATIONS", "CAPABILITY_GRID", "STATS_BAND", "CTA_BAND", "SEARCH_DISCOVERY", "CATALOG_DISCOVERY", "ANNOUNCEMENTS"},
    "chartSections": {"TREND_CHART", "COMPARISON_CHART", "DISTRIBUTION_CHART", "KPI_STRIP"},
    "metrics": {"COUNT_OVER_TIME", "AMOUNT_OVER_TIME", "STATUS_DISTRIBUTION", "CATEGORY_COMPARISON"},
}

