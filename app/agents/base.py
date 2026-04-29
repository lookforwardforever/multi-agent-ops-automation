from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from app.core.database import Database


@dataclass
class AgentContext:
    job_id: str
    goal: str
    context: dict[str, Any]
    dry_run: bool
    memory: dict[str, Any] = field(default_factory=dict)
    db: Database | None = None

    def log(self, agent: str, message: str, data: dict[str, Any] | None = None, level: str = "info") -> None:
        if self.db:
            self.db.append_log(self.job_id, agent, message, data, level)


class Agent(Protocol):
    name: str

    def run(self, ctx: AgentContext) -> dict[str, Any]:
        ...


class BaseAgent:
    name = "base"

    def log(self, ctx: AgentContext, message: str, data: dict[str, Any] | None = None, level: str = "info") -> None:
        ctx.log(self.name, message, data, level)
