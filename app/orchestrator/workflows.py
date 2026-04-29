from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


WORKFLOW_DIR = Path("workflows")


def list_workflows() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if not WORKFLOW_DIR.exists():
        return items
    for path in sorted(WORKFLOW_DIR.glob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except Exception as exc:
            data = {"name": path.stem, "error": str(exc)}
        data["file"] = str(path)
        items.append(data)
    return items
