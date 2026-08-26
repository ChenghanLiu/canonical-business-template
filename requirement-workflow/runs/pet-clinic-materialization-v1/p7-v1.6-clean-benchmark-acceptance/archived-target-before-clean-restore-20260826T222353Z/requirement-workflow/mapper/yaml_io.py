"""Small YAML/JSON helpers for Canonical Mapper V1."""

import json
import subprocess
from pathlib import Path
from functools import lru_cache

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


def read_structured(path):
    if path is None:
        return {}
    return _read_structured_cached(str(Path(path).resolve()))


@lru_cache(maxsize=256)
def _read_structured_cached(path_text):
    path = Path(path_text)
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    command = [
        "ruby",
        "-ryaml",
        "-rjson",
        "-e",
        "puts JSON.generate(YAML.load_file(ARGV[0]))",
        str(path),
    ]
    result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(result.stdout or "{}") or {}


def write_yaml(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if yaml is not None:
        with path.open("w", encoding="utf-8") as handle:
            yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=True)
        return
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
