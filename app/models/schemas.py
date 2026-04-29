from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    goal: str = Field(..., min_length=3, description="运营自动化目标")
    context: dict[str, Any] = Field(default_factory=dict, description="受众、渠道、预算、素材等上下文")
    dry_run: bool = Field(default=True, description="是否只演练不真实执行")


class JobSummary(BaseModel):
    id: str
    goal: str
    context: dict[str, Any]
    dry_run: bool
    status: Literal["queued", "running", "completed", "failed"] | str
    result: dict[str, Any]
    created_at: str
    updated_at: str


class LogItem(BaseModel):
    id: int
    job_id: str
    agent: str
    level: str
    message: str
    data: dict[str, Any]
    created_at: str


class JobDetail(JobSummary):
    logs: list[LogItem]
