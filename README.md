# 多 Agent 协同运营自动化系统

这是一个可直接运行的 Python/FastAPI 项目，用于演示“多 Agent 协同 + 运营自动化”的完整工程骨架。系统内置 5 个 Agent：

- **PlannerAgent**：把运营目标拆成可执行计划
- **ResearchAgent**：从输入上下文中提炼受众、渠道、约束、风险信号
- **ExecutorAgent**：按计划生成运营动作草稿，例如活动 brief、客户回复、工单、Webhook 请求
- **ReviewerAgent**：对外发内容、敏感词、数据缺失、合规风险做自动审查
- **ReporterAgent**：输出最终运营报告、指标、待办事项

默认是安全的 **dry-run** 模式，不会真的发邮件、发消息或调用外部系统；接入真实系统时，只需要在 `app/services/actions.py` 中替换对应动作实现。

## 适合填写成果描述的亮点

- 解决运营流程中需求拆解、内容生成、风险审核、执行记录分散的问题。
- 通过 Planner / Research / Executor / Reviewer / Reporter 多 Agent 分工协作，实现自动化运营闭环。
- 支持 API、网页控制台、CLI 三种入口。
- 支持 SQLite 持久化任务、日志和执行结果。
- 支持可配置工作流，样例见 `workflows/marketing_ops.yaml`。
- 支持可选 LLM 接入；没有 API Key 时也能用规则引擎完整跑通。

## 快速开始

```bash
cd multi_agent_ops_automation
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

打开浏览器访问：

```text
http://127.0.0.1:8000
```

## CLI 运行

```bash
python -m app.cli "为新用户做一次 7 天转化运营活动，要求先生成计划，再产出短信和邮件草稿，并给出风险审查" \
  --context '{"audience":"新注册未付费用户","channel":"email,sms","deadline":"本周五","offer":"7天会员试用"}'
```

## Docker 运行

```bash
docker compose up --build
```

## 可选：接入真实 LLM

复制 `.env.example` 为 `.env`，配置：

```bash
OPS_USE_LLM=true
OPENAI_API_KEY=你的key
OPS_LLM_MODEL=gpt-4o-mini
```

没有这些配置时，系统会自动使用本地规则模式，仍然可以完整运行。

## API 示例

创建任务：

```bash
curl -X POST http://127.0.0.1:8000/api/jobs \
  -H 'Content-Type: application/json' \
  -d '{
    "goal":"为沉默用户设计一次召回活动，生成执行计划、文案和风险审查",
    "context":{"audience":"30天未登录用户","channel":"短信+邮件","budget":"低成本","deadline":"3天内"},
    "dry_run":true
  }'
```

查询任务：

```bash
curl http://127.0.0.1:8000/api/jobs/<job_id>
```

## 项目结构

```text
app/
  main.py                  FastAPI 入口
  cli.py                   命令行入口
  agents/                  多 Agent 实现
  core/                    配置和数据库
  models/                  Pydantic 数据模型
  orchestrator/            编排引擎
  services/                LLM 和运营动作服务
  static/                  前端页面
workflows/                 工作流样例
tests/                     单元测试
```

## 二次开发建议

1. 在 `app/services/actions.py` 接入真实 CRM、飞书、Slack、邮件、工单系统。
2. 在 `app/agents/reviewer.py` 加入公司审核规则、禁用词、品牌语气规范。
3. 在 `workflows/*.yaml` 中增加更多运营场景，例如用户召回、销售线索分配、内容排期、客户成功跟进。
4. 将 SQLite 替换为 PostgreSQL，并把后台执行替换为 Celery/RQ，就可以扩展到生产级任务队列。
