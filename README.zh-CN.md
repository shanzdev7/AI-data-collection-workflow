# 高校政策采集工作流 Demo

中文 | [English](README.md)

高校政策采集工作流是一个 AI 辅助的数据工作流，用于从高校官网、院系页面、通知公告和附件中，自动采集、核验和整理大规模升学政策信息。它的目标不是简单爬取网页，而是把分散的政策信号转化为带来源链接、证据文本、审核字段和处理步骤的数据记录。

这个项目的长期目标，是为学生、升学顾问、教育机构和研究机构提供真实可靠的政策数据源，覆盖推免保研、夏令营、综合评价/加分规则、转专业等高校升学相关路径。相比人工复制的零散信息或无法追溯的二手总结，这套 workflow 更强调官方来源、证据链、可复核过程和可持续更新。

这是该工作流的公开 demo。它展示政策信号如何从学校目标列表进入搜索任务、候选链接、审核证据、政策年份元数据，并最终生成可检查的 CSV 视图。

demo 可以用标准 Python 本地运行。它使用 mock 搜索和 mock 年份元数据提取，因此评审者不需要 API key、不需要联网，也不需要接触私有 prompt 或生产数据。

<<<<<<< HEAD
该 workflow 架构基于 LangGraph 的分阶段状态图模型建立，用于组织政策发现、任务路由、证据处理和人工审核节点。公开 demo 为了方便阅读和复现，保留为零依赖的轻量 runner，但整体仍保持同样的分阶段 workflow 结构。
=======
生产私有版本在早期发现与路由阶段使用了 **LangGraph** 风格的分阶段**编排**；公开版本为了方便阅读和复现，保留为零依赖的轻量 runner。
>>>>>>> 578e9bd38bb1c522267e71c6f7cf9258a8a07e66

## Dashboard 预览

下图是基于公开 demo 运行结果制作的脱敏 dashboard 截图式预览。

![交互式 workflow dashboard 预览](assets/dashboard-preview.png)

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
| 政策元数据提取 | `examples/output/policy_extractions.csv` | 9 |
| 最终视图 | `examples/output/final_policy_view.csv` | 9 |

最终视图包含政策标题、类别、主题、检测到的政策年份、来源链接和置信度元数据。

## 展示能力

- 配置驱动的 workflow 执行
- 基于 LangGraph 的分阶段 workflow 架构
- 阶段之间稳定的 CSV 数据契约
- evidence-first 的处理方式和人工审核字段
- 候选质量过滤与去重
- 政策年份和时间线元数据提取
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

真实 CSV 模式是本地确定性流程：不调用搜索 API、不调用 LLM API、不联网。如果 `examples/real_output/` 包含真实政策数据，请不要公开发布。

## 项目结构

```text
github_demo/
  assets/
    dashboard-preview.png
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

- 真实高校或机构数据
- 真实搜索 provider 集成
- 生产级过滤策略
- 私有 LLM prompt
- 原始 HTML、附件、日志或生产批次数据

## 合作联系

如果你对高校政策数据、升学政策知识库、教育科技数据合作或定制采集感兴趣，可以通过以下方式联系：

- Email: contact@jadebeyond.com
- Website: https://jadebeyond.com

