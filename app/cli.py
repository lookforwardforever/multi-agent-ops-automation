from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.core.database import Database
from app.orchestrator.engine import MultiAgentEngine


def parse_context(raw: str | None) -> dict[str, Any]:
    if not raw:
        return {}
    path = Path(raw)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(raw)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run multi-agent ops automation from CLI")
    parser.add_argument("goal", help="运营自动化目标")
    parser.add_argument("--context", default=None, help="JSON 字符串或 JSON 文件路径")
    parser.add_argument("--real", action="store_true", help="切换到真实执行模式，默认 dry-run")
    args = parser.parse_args()

    settings.ensure_data_dir()
    db = Database(settings.database_path)
    engine = MultiAgentEngine(db)
    job_id = engine.create_job(args.goal, parse_context(args.context), dry_run=not args.real)
    result = engine.run(job_id)
    print(json.dumps({"job_id": job_id, "result": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
