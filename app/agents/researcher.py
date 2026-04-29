from __future__ import annotations

import re
from typing import Any

from app.agents.base import AgentContext, BaseAgent


class ResearchAgent(BaseAgent):
    name = "ResearchAgent"

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        self.log(ctx, "开始分析运营上下文")
        text = ctx.goal + " " + " ".join(f"{k}:{v}" for k, v in ctx.context.items())
        insights = {
            "audience": ctx.context.get("audience") or self._extract_after(text, ["受众", "用户", "audience"]) or "待确认目标用户",
            "channels": ctx.memory.get("plan", {}).get("channels", [ctx.context.get("channel", "email")]),
            "deadline": ctx.context.get("deadline") or self._extract_after(text, ["截止", "deadline", "本周", "今天", "明天"]) or "未指定",
            "budget": ctx.context.get("budget", "未指定"),
            "offer": ctx.context.get("offer", "价值权益/产品亮点"),
            "constraints": self._detect_constraints(text),
            "risk_signals": self._detect_risks(text),
        }
        ctx.memory["research"] = insights
        self.log(ctx, "已提取关键信息", insights)
        return insights

    @staticmethod
    def _extract_after(text: str, keys: list[str]) -> str | None:
        for key in keys:
            match = re.search(rf"{key}[:：]?([^，,。\n]+)", text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None

    @staticmethod
    def _detect_constraints(text: str) -> list[str]:
        constraints: list[str] = []
        if any(word in text for word in ["低成本", "预算低", "免费"]):
            constraints.append("预算敏感，优先使用低成本渠道和自动化触达")
        if any(word in text for word in ["合规", "隐私", "退订"]):
            constraints.append("需要保留合规提醒、退订方式和隐私保护措辞")
        if any(word in text for word in ["今天", "明天", "紧急", "3天"]):
            constraints.append("时间紧，需要减少人工依赖并优先复用模板")
        return constraints or ["暂无明确约束"]

    @staticmethod
    def _detect_risks(text: str) -> list[str]:
        risks: list[str] = []
        for word in ["保证", "一定", "最高", "返现", "免费", "敏感", "隐私"]:
            if word in text:
                risks.append(f"包含潜在风险词：{word}")
        return risks
