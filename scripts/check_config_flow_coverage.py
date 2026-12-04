"""Require complete statement and branch coverage of the config flow."""

import json
from pathlib import Path
import sys

report = json.loads(Path("coverage.json").read_text())
summary = report["files"]["custom_components/zentraly/config_flow.py"]["summary"]
if summary["missing_lines"] or summary.get("missing_branches", 0):
    sys.exit("Config flow must retain 100% statement and branch coverage")
