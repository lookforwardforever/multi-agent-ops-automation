from __future__ import annotations

from typing import Any

from app.agents.base import AgentContext, BaseAgent
from app.services.actions import action_registry


class ReporterAgent(BaseAgent):
    name = "ReporterAgent"

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        self.log(ctx, "开始生成最终报告")
        plan = ctx.memory.get("plan", {})
        research = ctx.memory.get("research", {})
        execution = ctx.memory.get("execution", {})
        review = ctx.memory.get("review", {})
        actions = execution.get("actions", [])
        report = {
            "job_id": ctx.job_id,
            "goal": ctx.goal,
            "summary": self._summary(plan, research, actions, review),
            "plan": plan,
            "research": research,
            "execution": execution,
            "review": review,
            "metrics": {
                "agent_count": 5,
                "action_count": len(actions),
                "risk_score": review.get("risk_score", 0),
                "approval_required": review.get("approval_required", False),
                "dry_run": ctx.dry_run,
            },
            "next_steps": self._next_steps(review),
        }
        file_result = action_registry.write_report_file(ctx.job_id, report, ctx.dry_run).to_dict()
        report["artifacts"] = [file_result]
        ctx.memory["report"] = report
        self.log(ctx, "最终报告已生成", {"metrics": report["metrics"], "artifacts": report["artifacts"]})
        return report

    @staticmethod
    def _summary(plan: dict[str, Any], research: dict[str, Any], actions: list[dict[str, Any]], review: dict[str, Any]) -> str:
        return (
            f"系统已围绕目标用户“{research.get('audience', '未知')}”生成运营自动化方案。"
            f"策略为：{plan.get('strategy', '未指定')}。"
            f"共生成 {len(actions)} 个动作，风险结论为 {review.get('decision', 'unknown')}。"
        )

    @staticmethod
    def _next_steps(review: dict[str, Any]) -> list[str]:
        if review.get("approval_required"):
            return ["补充缺失信息", "由运营负责人确认触达名单和发送时间", "处理风险项后再切换真实执行模式"]
        return ["确认发送窗口", "接入真实渠道执行", "跟踪打开率、点击率和转化率"]
