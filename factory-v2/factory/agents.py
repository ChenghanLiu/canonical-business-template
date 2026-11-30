"""Small AI protocols; fixtures and real Codex implementations share these."""
from pathlib import Path
from typing import Protocol


class Builder(Protocol):
    def build(self, source: Path, checklist: list, requirements: str, evidence: Path) -> None: ...


class Fixer(Protocol):
    def fix(self, source: Path, checklist: list, requirements: str, failures: dict, evidence: Path) -> None: ...


class AssetLocalizer(Protocol):
    def localize(self, source_url: str, destination: Path) -> dict: ...


class ProductFinisher(Protocol):
    def finish(self, frontend: Path, accepted: dict, requirements: str, inputs: Path,
               screenshots: list, evidence: Path) -> None: ...


class DisconnectedAgent:
    def build(self, source, checklist, requirements, evidence):
        raise RuntimeError('Builder is not connected. No provider was invoked.')
