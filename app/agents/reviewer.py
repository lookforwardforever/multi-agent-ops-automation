from __future__ import annotations

import re
from typing import Any

from app.agents.base import AgentContext, BaseAgent


class ReviewerAgent(BaseAgent):
    name = "ReviewerAgent"

    BLOCK_WORDS = ["保证收益", "100%", "绝对", "一定成功", "稳赚", "无风险"]
    SENSITIVE_FIELDS = ["身份证", "手机号", "银行卡", "密码", "token", "secret", "api_key"]

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        self.log(ctx, "开始风险审查")
        execution = ctx.memory.get("execution", {})
        text = str(execution) + " " + ctx.goal + " " + str(ctx.context)
        issues: list[dict[str, Any]] = []

        for word in self.BLOCK_WORDS:
            if word.lower() in text.lower():
                issues.append({"level": "high", "type": "forbidden_claim", "message": f"发现高风险承诺：{word}"})
        for word in self.SENSITIVE_FIELDS:
            if word.lower() in text.lower():
                issues.append({"level": "medium", "type": "sensitive_data", "message": f"可能包含敏感字段：{word}"})

        if "待确认" in text or "未指定" in text:
            issues.append({"level": "medium", "type": "missing_info", "message": "存在待确认或未指定信息，建议人工补充后再执行"})

        if not ctx.dry_run:
            issues.append({"level": "medium", "type": "real_execution", "message": "当前为真实执行模式，外部触达前建议人工审批"})

        channel_text = " ".join(map(str, ctx.memory.get("research", {}).get("channels", [])))
        if re.search(r"短信|sms", channel_text, re.IGNORECASE):
            issues.append({"level": "low", "type": "unsubscribe", "message": "短信触达需包含退订方式并控制发送频次"})

        high_count = sum(1 for item in issues if item["level"] == "high")
        medium_count = sum(1 for item in issues if item["level"] == "medium")
        decision = "blocked" if high_count else "needs_review" if medium_count else "approved"
        review = {
            "decision": decision,
            "risk_score": min(100, high_count * 50 + medium_count * 20 + len(issues) * 5),
            "issues": issues,
            "approval_required": decision != "approved",
        }
        ctx.memory["review"] = review
        self.log(ctx, "风险审查完成", review, level="warning" if decision != "approved" else "info")
        return review
