"""Validate packaged evidence for the internal Bronze baseline."""

import json
from pathlib import Path
import re
import tomllib

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components/zentraly"
BRONZE_RULES = (
    "action-setup",
    "appropriate-polling",
    "brands",
    "common-modules",
    "config-flow-test-coverage",
    "config-flow",
    "dependency-transparency",
    "docs-actions",
    "docs-conditions",
    "docs-high-level-description",
    "docs-installation-instructions",
    "docs-removal-instructions",
    "docs-triggers",
    "entity-event-setup",
    "entity-unique-id",
    "has-entity-name",
    "runtime-data",
    "test-before-configure",
    "test-before-setup",
    "unique-config-entry",
)


def validate() -> None:
    """Check metadata and artifacts, leaving code judgments to the audit."""
    manifest = json.loads((INTEGRATION / "manifest.json").read_text())
    hacs = json.loads((ROOT / "hacs.json").read_text())
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    if manifest["version"] != project["project"]["version"]:
        raise ValueError("Integration and project versions differ")
    if not hacs["homeassistant"]:
        raise ValueError("The minimum HA version is missing")
    if "quality_scale" in manifest:
        raise ValueError("Do not claim an official custom-integration tier")
    rules = yaml.safe_load((INTEGRATION / "quality_scale.yaml").read_text())["rules"]
    for name in BRONZE_RULES:
        rule = rules[name]
        status = rule if isinstance(rule, str) else rule["status"]
        if status not in ("done", "exempt"):
            raise ValueError(f"Incomplete Bronze baseline: {name}")
        if status == "exempt" and not rule.get("comment"):
            raise ValueError(f"Undocumented exemption: {name}")
    for name, size in (("icon.png", (256, 256)), ("icon@2x.png", (512, 512))):
        with Image.open(INTEGRATION / "brand" / name) as image:
            if image.format != "PNG" or image.size != size:
                raise ValueError(f"Invalid icon: {name}")
            image.verify()
    for language in ("en", "es"):
        translation = json.loads(
            (INTEGRATION / "translations" / f"{language}.json").read_text()
        )
        if not translation.get("config") or "[%key:" in json.dumps(translation):
            raise ValueError(f"Incomplete packaged translation: {language}")
    for name in (
        "README.md",
        "docs/installation.md",
        "docs/devices.md",
        "docs/operation.md",
        "docs/testing.md",
        "docs/quality.md",
        "docs/bronze-audit.md",
        "docs/releases.md",
        "docs/release-notes/0.1.0.md",
    ):
        document = ROOT / name
        text = document.read_text()
        if "{%" in text:
            raise ValueError(
                f"Website-only template syntax in public documentation: {name}"
            )
        for link in re.findall(r"\]\(([^)]+)\)", text):
            target = link.split("#", 1)[0]
            if (
                target
                and not re.match(r"[a-z]+:", target)
                and not (document.parent / target).exists()
            ):
                raise ValueError(f"Broken relative link in {name}: {link}")
    print(
        "Internal Bronze artifact checks passed; manual audit and physical tests remain separate."
    )


if __name__ == "__main__":
    validate()
