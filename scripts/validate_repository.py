"""Validate release metadata and JSON files without importing Home Assistant."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components" / "techathome_climate"


def load_json(path: Path) -> dict:
    """Load a JSON object and report its path on failure."""
    with path.open(encoding="utf-8") as source:
        value = json.load(source)
    if not isinstance(value, dict):
        raise TypeError(f"{path.relative_to(ROOT)} must contain a JSON object")
    return value


def main() -> None:
    """Run repository-level release checks."""
    json_files = sorted(ROOT.rglob("*.json"))
    documents = {path: load_json(path) for path in json_files}
    manifest = documents[INTEGRATION / "manifest.json"]
    hacs = documents[ROOT / "hacs.json"]
    init_text = (INTEGRATION / "__init__.py").read_text(encoding="utf-8")

    assert manifest["domain"] == INTEGRATION.name
    assert manifest["version"] == "1.0.0"
    assert 'VERSION = "1.0.0"' in init_text
    assert hacs["homeassistant"] == "2026.11.0"
    assert manifest["requirements"] == []

    strings = documents[INTEGRATION / "strings.json"]
    for language in ("pt", "en", "fr"):
        translation = documents[INTEGRATION / "translations" / f"{language}.json"]
        assert translation.keys() == strings.keys()
        assert translation["entity"].keys() == strings["entity"].keys()
        for platform, definitions in strings["entity"].items():
            assert translation["entity"][platform].keys() == definitions.keys()

    print(f"Validated {len(json_files)} JSON files and release metadata")


if __name__ == "__main__":
    main()
