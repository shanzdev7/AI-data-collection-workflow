# AI 数据采集工作流 Demo

中文 | [English](README.md)

AI 数据采集工作流是一个可公开展示的、配置驱动的 evidence-first 数据采集 pipeline demo。它展示如何把分散在公开网页中的信号，转化为可追溯的数据记录、可审核的 CSV 输出，以及可交互操作的本地 workflow dashboard。

从架构上看，这是一个基于 workflow engine 思路的数据抓取框架展示。系统被组织成一个可编排的 staged state graph：每个 pipeline node 都有明确的输入/输出契约，生成可审计的中间产物，并把状态传递给下一个节点。这种设计让数据采集过程更可观察、可复现，也更容易迁移到不同数据领域。

本仓库使用“高校政策年份元数据”作为示例场景。这个场景适合用来展示数据采集工作流中的典型问题：官方来源发现、异构网页处理、候选链接过滤、证据记录、审核字段、年份/时间线元数据提取等。但这套 workflow 模式本身并不限于高校政策，也可以迁移到其他公开网络数据、机构知识库、政策情报、市场研究数据或企业内部数据运营场景。

这个仓库刻意定位为“数据采集工作流搭建能力”的公开 demo，而不是某个垂直行业生产数据产品。它不包含私有数据集、生产 provider 适配、私有 prompt、完整解析规则、客户数据，也不包含任何公司特定业务资产。

该架构基于 LangGraph 的分阶段状态图模型建立，用于组织数据发现、任务路由、证据处理和人工审核节点。公开 demo 为了方便阅读和复现，保留为零依赖的轻量 runner，但整体仍保持同样的分阶段 workflow 结构。

## Dashboard 预览

dashboard 展示 workflow 状态、输入/输出文件、行数、步骤运行、日志和 CSV 预览。

![交互式 workflow dashboard 预览](assets/dashboard-preview-eng.png)

## 可复现运行结果

启动交互式 dashboard：

```bash
python scripts/dashboard_demo.py
```

然后打开：

```text
http://127.0.0.1:8765
```

你可以在浏览器里运行单个 workflow 步骤、运行完整流程、刷新状态，并预览生成的 CSV 文件。

也可以直接运行命令行 workflow：

```bash
python scripts/run_demo.py --config configs/workflow_demo.json --overwrite
```

预期输出：

| 阶段 | 输出文件 | 行数 |
|---|---:|---:|
| 输入目标 | `examples/input/schools.csv` | 3 |
| 生成搜索任务 | `examples/output/search_tasks.csv` | 15 |
| mock 搜索 | `examples/output/link_candidates.csv` | 45 |
| 候选过滤 | `examples/output/link_candidates_clean.csv` | 45 |
| 构建 evidence | `examples/output/evidence.csv` | 9 |
| 元数据任务 | `examples/output/extraction_tasks.csv` | 9 |
| 元数据提取 | `examples/output/policy_extractions.csv` | 9 |
| 最终视图 | `examples/output/final_policy_view.csv` | 9 |

最终视图包含记录标题、类别、主题、检测到的年份元数据、来源链接和置信度元数据。

## 展示能力

- 配置驱动的 workflow 执行
- workflow engine 与 workflow orchestration 思路
- 基于 LangGraph 的分阶段 workflow 架构
- state graph 设计和明确的 pipeline node
- 阶段之间稳定的 CSV 数据契约
- evidence-first 的处理方式和人工审核字段
- 候选质量过滤与去重
- 年份和时间线元数据提取
- 可交互的本地 dashboard，用于步骤运行和 CSV 预览
- 可用于审核或下游导入的小型最终视图

## 可选：真实 CSV 模式

如果你本地有私有工作流输出，可以用公开的元数据提取器读取真实 `base7` 或 `base8` CSV：

```bash
python scripts/run_real_csv_demo.py \
  --input-csv ../data/verified/batch_002/base8_A_advancement_policy_extraction_tasks.csv \
  --category A \
  --limit 20 \
  --overwrite
```

输出会写入：

```text
examples/real_output/
```

真实 CSV 模式是本地确定性流程：不调用搜索 API、不调用 LLM API、不联网。如果 `examples/real_output/` 包含真实数据，请不要公开发布。

## 项目结构

```text
github_demo/
  assets/
    dashboard-preview-eng.png
  configs/
    workflow_demo.json
  docs/
    architecture.md
    architecture.zh-CN.md
    data_contract.md
    data_contract.zh-CN.md
  examples/
    input/
      schools.csv
    output/
      .gitkeep
  scripts/
    dashboard_demo.py
    run_demo.py
    run_real_csv_demo.py
  src/
    policy_workflow_demo/
      csv_io.py
      mock_services.py
      quality_rules.py
      real_extractor.py
      schema.py
      step_runner.py
```

## 不包含的内容

- 真实机构、客户、用户或公司数据
- 真实搜索 provider 集成
- 生产级过滤策略
- 私有 LLM prompt
- 原始 HTML、附件、日志或生产批次数据
- 公司特定 workflow 或业务资产

## 合作联系

如果你对公开网络数据、机构知识库、政策情报、市场研究数据，或定制化数据采集工作流的搭建感兴趣，可以通过以下方式联系：

- Email: contact@jadebeyond.com
- Website: https://jadebeyond.com
