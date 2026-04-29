from __future__ import annotations

from typing import Any

from app.agents.base import AgentContext, BaseAgent
from app.services.llm import llm_service


class PlannerAgent(BaseAgent):
    name = "PlannerAgent"

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        self.log(ctx, "开始拆解运营目标", {"goal": ctx.goal})
        llm_plan = llm_service.generate_json(
            "你是运营自动化规划 Agent，擅长把目标拆成多角色协作流程。",
            f"目标：{ctx.goal}\n上下文：{ctx.context}\n返回字段：strategy, steps, expected_outputs, risks",
        )
        if llm_plan:
            plan = llm_plan
        else:
            plan = self._fallback_plan(ctx.goal, ctx.context)
        ctx.memory["plan"] = plan
        self.log(ctx, "已生成执行计划", plan)
        return plan

    def _fallback_plan(self, goal: str, context: dict[str, Any]) -> dict[str, Any]:
        channels = self._detect_channels(goal, context)
        steps: list[dict[str, Any]] = [
            {"id": "s1", "agent": "ResearchAgent", "task": "提取受众、渠道、时间、预算、素材和约束", "depends_on": []},
            {"id": "s2", "agent": "ExecutorAgent", "task": "生成活动 brief、文案草稿和执行工单", "depends_on": ["s1"]},
            {"id": "s3", "agent": "ReviewerAgent", "task": "审查合规风险、品牌风险、数据缺口和人工确认点", "depends_on": ["s2"]},
            {"id": "s4", "agent": "ReporterAgent", "task": "汇总方案、动作记录、风险结论和下一步", "depends_on": ["s3"]},
        ]
        if any(word in goal for word in ["召回", "沉默", "流失"]):
            strategy = "用户召回：用低成本渠道触达沉默用户，先强调价值，再提供明确行动入口。"
        elif any(word in goal.lower() for word in ["lead", "销售", "线索"]):
            strategy = "销售运营：自动分层线索，生成跟进任务和话术，提高响应速度。"
        elif any(word in goal for word in ["内容", "社媒", "小红书", "公众号"]):
            strategy = "内容运营：按主题、渠道和发布时间自动生成排期与草稿。"
        else:
            strategy = "通用运营自动化：先拆解目标，再生成草稿，最后审查风险并沉淀报告。"
        return {
            "strategy": strategy,
            "channels": channels,
            "steps": steps,
            "expected_outputs": ["执行计划", "活动 brief", "渠道文案", "执行工单", "风险审查", "最终报告"],
            "risks": ["目标受众不清晰", "优惠或承诺表述过强", "外部发送需要人工审批"],
        }

    @staticmethod
    def _detect_channels(goal: str, context: dict[str, Any]) -> list[str]:
        text = (goal + " " + " ".join(str(v) for v in context.values())).lower()
        channels: list[str] = []
        if "sms" in text or "短信" in text:
            channels.append("sms")
        if "email" in text or "邮件" in text:
            channels.append("email")
        if "webhook" in text or "飞书" in text or "slack" in text:
            channels.append("webhook")
        if not channels:
            channels = ["email"]
        return channels
