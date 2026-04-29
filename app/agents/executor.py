from __future__ import annotations

from typing import Any

from app.agents.base import AgentContext, BaseAgent
from app.services.actions import action_registry


class ExecutorAgent(BaseAgent):
    name = "ExecutorAgent"

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        self.log(ctx, "开始生成运营动作")
        research = ctx.memory.get("research", {})
        channels = research.get("channels") or ["email"]
        if isinstance(channels, str):
            channels = [item.strip() for item in channels.replace("+", ",").split(",") if item.strip()]

        results: list[dict[str, Any]] = []
        brief_payload = {
            "title": "多 Agent 自动化运营活动",
            "audience": research.get("audience"),
            "channels": channels,
            "core_message": f"面向{research.get('audience')}传达{research.get('offer')}的价值",
            "cta": "立即查看",
            "success_metrics": ["触达人数", "打开率", "点击率", "转化率", "退订率"],
        }
        results.append(action_registry.create_campaign_brief(brief_payload, ctx.dry_run).to_dict())

        for channel in channels:
            normalized = "sms" if channel in {"短信", "sms"} else "email" if channel in {"邮件", "email"} else "webhook"
            if normalized in {"sms", "email"}:
                results.append(
                    action_registry.draft_message(
                        {
                            "audience": research.get("audience"),
                            "offer": research.get("offer"),
                            "channel": normalized,
                        },
                        ctx.dry_run,
                    ).to_dict()
                )
            else:
                results.append(
                    action_registry.post_webhook(
                        {"event": "ops_campaign_ready", "audience": research.get("audience"), "channel": channel},
                        ctx.dry_run,
                    ).to_dict()
                )

        results.append(
            action_registry.create_ticket(
                {
                    "title": f"执行运营活动：{ctx.goal[:40]}",
                    "owner": "ops-owner",
                    "priority": "high" if research.get("deadline") != "未指定" else "medium",
                    "description": "请确认活动名单、渠道配置、发送时间和审批状态。",
                },
                ctx.dry_run,
            ).to_dict()
        )
        output = {"actions": results, "dry_run": ctx.dry_run}
        ctx.memory["execution"] = output
        self.log(ctx, "已生成运营动作", output)
        return output
