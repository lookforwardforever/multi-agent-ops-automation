from __future__ import annotations

import traceback
import uuid
from typing import Any

from app.agents import ExecutorAgent, PlannerAgent, ReporterAgent, ResearchAgent, ReviewerAgent
from app.agents.base import AgentContext
from app.core.database import Database


class MultiAgentEngine:
    """Sequential multi-agent orchestration engine.

    It keeps the implementation intentionally simple: all agents share a memory
    dictionary and append structured logs to SQLite. This makes the system easy
    to inspect, test, and extend.
    """

    def __init__(self, db: Database):
        self.db = db
        self.agents = [PlannerAgent(), ResearchAgent(), ExecutorAgent(), ReviewerAgent(), ReporterAgent()]

    def create_job(self, goal: str, context: dict[str, Any] | None = None, dry_run: bool = True) -> str:
        job_id = uuid.uuid4().hex
        self.db.create_job(job_id, goal, context or {}, dry_run)
        self.db.append_log(job_id, "System", "任务已进入队列", {"dry_run": dry_run})
        return job_id

    def run(self, job_id: str) -> dict[str, Any]:
        job = self.db.get_job(job_id)
        if not job:
            raise ValueError(f"job not found: {job_id}")
        self.db.update_job(job_id, status="running")
        ctx = AgentContext(
            job_id=job_id,
            goal=job["goal"],
            context=job["context"],
            dry_run=job["dry_run"],
            db=self.db,
        )
        try:
            for agent in self.agents:
                ctx.log("System", f"开始执行 {agent.name}")
                agent.run(ctx)
                ctx.log("System", f"完成执行 {agent.name}")
            result = ctx.memory.get("report", ctx.memory)
            self.db.update_job(job_id, status="completed", result=result)
            self.db.append_log(job_id, "System", "任务执行完成", {"status": "completed"})
            return result
        except Exception as exc:  # pragma: no cover - defensive logging
            error = {"error": str(exc), "traceback": traceback.format_exc(limit=6)}
            self.db.update_job(job_id, status="failed", result=error)
            self.db.append_log(job_id, "System", "任务执行失败", error, level="error")
            return error

    def agent_descriptions(self) -> list[dict[str, str]]:
        return [
            {"name": "PlannerAgent", "role": "把运营目标拆成多 Agent 协作计划"},
            {"name": "ResearchAgent", "role": "提取受众、渠道、时间、预算、约束和风险信号"},
            {"name": "ExecutorAgent", "role": "生成 brief、渠道文案、工单、Webhook 等运营动作"},
            {"name": "ReviewerAgent", "role": "进行合规、品牌、敏感数据和人工审批审查"},
            {"name": "ReporterAgent", "role": "汇总最终报告、指标和下一步建议"},
        ]
