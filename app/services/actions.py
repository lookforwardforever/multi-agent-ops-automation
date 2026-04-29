from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from app.core.config import settings


@dataclass
class ActionResult:
    action: str
    ok: bool
    dry_run: bool
    message: str
    payload: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ActionRegistry:
    """Operational actions. Defaults to dry-run for safety."""

    def create_campaign_brief(self, payload: dict[str, Any], dry_run: bool = True) -> ActionResult:
        brief = {
            "title": payload.get("title") or "运营活动执行 brief",
            "audience": payload.get("audience", "待补充受众"),
            "channels": payload.get("channels", ["email"]),
            "core_message": payload.get("core_message", "围绕用户当前痛点给出明确价值主张"),
            "cta": payload.get("cta", "立即体验"),
            "success_metrics": payload.get("success_metrics", ["打开率", "点击率", "转化率"]),
        }
        return ActionResult("create_campaign_brief", True, dry_run, "已生成活动 brief", {"brief": brief})

    def draft_message(self, payload: dict[str, Any], dry_run: bool = True) -> ActionResult:
        audience = payload.get("audience", "目标用户")
        offer = payload.get("offer", "专属权益")
        channel = payload.get("channel", "email")
        if channel == "sms":
            text = f"【品牌名】{audience}您好，您的{offer}已准备好。点击链接立即查看，退订回T。"
        else:
            text = (
                f"主题：为你准备了{offer}\n\n"
                f"你好，{audience}：\n"
                f"我们注意到你可能正在寻找更高效的解决方案，因此准备了{offer}。"
                "你可以点击下方按钮查看详情。\n\n"
                "行动按钮：立即体验\n"
            )
        return ActionResult("draft_message", True, dry_run, "已生成运营文案草稿", {"channel": channel, "text": text})

    def create_ticket(self, payload: dict[str, Any], dry_run: bool = True) -> ActionResult:
        ticket = {
            "title": payload.get("title", "运营自动化待办"),
            "owner": payload.get("owner", "ops"),
            "priority": payload.get("priority", "medium"),
            "description": payload.get("description", "由多 Agent 系统自动生成的运营执行任务"),
        }
        return ActionResult("create_ticket", True, dry_run, "已生成工单草稿", {"ticket": ticket})

    def post_webhook(self, payload: dict[str, Any], dry_run: bool = True) -> ActionResult:
        if dry_run or not settings.webhook_url:
            return ActionResult("post_webhook", True, True, "dry-run：未真实调用 webhook", {"request": payload})
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(settings.webhook_url, data=data, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8")
        return ActionResult("post_webhook", True, False, "已调用 webhook", {"response": body[:1000]})

    def write_report_file(self, job_id: str, report: dict[str, Any], dry_run: bool = True) -> ActionResult:
        out_dir = Path("data/reports")
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"{job_id}.json"
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return ActionResult("write_report_file", True, dry_run, "已写入本地报告文件", {"path": str(path)})


action_registry = ActionRegistry()
