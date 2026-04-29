from __future__ import annotations

from app.core.database import Database
from app.orchestrator.engine import MultiAgentEngine


def test_engine_completes_job(tmp_path):
    db = Database(str(tmp_path / "ops.db"))
    engine = MultiAgentEngine(db)
    job_id = engine.create_job(
        "为沉默用户做一次召回活动，生成邮件和短信草稿",
        {"audience": "30天未登录用户", "channel": "短信+邮件", "offer": "7天会员试用"},
        dry_run=True,
    )
    result = engine.run(job_id)
    job = db.get_job(job_id)
    logs = db.get_logs(job_id)
    assert job is not None
    assert job["status"] == "completed"
    assert result["metrics"]["agent_count"] == 5
    assert result["metrics"]["action_count"] >= 3
    assert len(logs) >= 5


def test_agent_descriptions(tmp_path):
    db = Database(str(tmp_path / "ops.db"))
    engine = MultiAgentEngine(db)
    names = [item["name"] for item in engine.agent_descriptions()]
    assert names == ["PlannerAgent", "ResearchAgent", "ExecutorAgent", "ReviewerAgent", "ReporterAgent"]
