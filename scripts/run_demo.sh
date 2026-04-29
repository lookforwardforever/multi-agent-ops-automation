#!/usr/bin/env bash
set -euo pipefail
python -m app.cli "为新注册未付费用户设计 7 天转化运营活动，输出计划、文案、工单和风险审查" --context '{"audience":"新注册未付费用户","channel":"email,sms","deadline":"本周五","offer":"7天会员试用"}'
