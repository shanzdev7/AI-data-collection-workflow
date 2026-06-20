# 架构说明

[English](architecture.md) | 中文

这个 demo 把可配置的公开网络数据采集 workflow 建模为一个分阶段、可审计的 pipeline。高校政策年份元数据只是其中的示例数据域。每个阶段读取 CSV 输入，执行一个小而确定的转换，然后把 CSV 输出交给下一阶段。

公开 demo 可以理解为一个轻量 workflow engine：它定义 pipeline nodes，通过编排规则组织执行顺序，记录基于文件的状态流转，并通过本地 dashboard 暴露运行状态。

该 workflow 架构基于 LangGraph 的分阶段状态图模型建立，用于组织数据发现、任务路由、证据处理和人工审核节点。公开仓库则刻意使用一个标准库实现的轻量 runner，方便用户直接阅读和运行，不需要安装额外 workflow 依赖。

## 分层

```text
配置层
  workflow_demo.json

Workflow 运行层
  step_runner.py

Workflow Dashboard
  dashboard_demo.py

Pipeline Nodes
  generate_search_tasks
  mock_search_candidates
  filter_candidates
  build_evidence
  make_extraction_tasks
  mock_extract_policies
  make_final_view

领域规则层
  quality_rules.py
  schema.py

Mock 外部服务层
  mock_services.py

存储边界
  examples/input 和 examples/output 下的 CSV 文件
```

## 为什么使用 CSV

公开 demo 使用 CSV 作为阶段边界，是因为它方便检查、审核和替换。在生产部署中，这些数据契约可以映射到数据库、对象存储或任务队列。

## 人工审核闭环

demo 中保留了 `review_status` 和 `ready_to_promote` 等字段。在生产流程里，这些字段可以让自动化步骤停在可信数据晋级之前，等待人工审核。

## 私有生产扩展

私有版本可以在这个 demo 的基础上扩展：

- 真实 web 搜索 provider
- 网页正文和附件解析
- LLM 辅助元数据提取或下游增强能力
- 跨来源去重
- 审核 dashboard
- 数据库导入任务
- 用于下游刷新的监控源
