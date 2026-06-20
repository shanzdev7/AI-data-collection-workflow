# 高校政策采集工作流 Demo

中文 | [English](README.md)

这是一个适合公开展示的高校政策信息采集工作流 demo。它用于展示项目架构、数据契约和可运行流程，但不会暴露生产数据、私有 prompt、搜索供应商、核心过滤规则或运营细节。

demo 默认使用 mock 搜索和 mock 年份元数据提取，因此本地运行不需要 API key，也不需要联网。

生产私有版本在早期发现与路由阶段使用了 LangGraph 风格的分阶段编排；公开 demo 为了方便招聘者或评审者直接运行，保留为零依赖的轻量 Python runner。

项目也包含一个可选的真实 CSV 模式，用于你在本地接入私有工作流已经生成的 `base7` 或 `base8` CSV，并用轻量本地规则提取真实政策文本中的年份/时间线元数据。真实输入和输出文件不应提交到公开仓库。

## 展示能力

- 配置驱动的 workflow 执行
- LangGraph 启发式的分阶段编排模型
- 阶段之间稳定的 CSV 数据契约
- evidence-first 的处理方式和人工审核字段
- 轻量质量过滤与去重
- mock 年份元数据提取并生成最终展示表

## 不包含的内容

- 真实高校或机构数据
- 真实搜索 provider 集成
- 生产级过滤策略
- 私有 LLM prompt
- 附件、日志、原始 HTML 或生产批次数据

## 快速运行

在 `github_demo` 目录下运行：

```bash
python scripts/run_demo.py --config configs/workflow_demo.json --overwrite
```

输出会写入：

```text
examples/output/
```

## 可选：真实 CSV 模式

如果你本地有私有工作流输出，可以运行：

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

真实 CSV 模式支持类似 `base8` 抽取任务表或 `base7` 已验证 evidence 表的输入。它是本地确定性流程：不调用搜索 API、不调用 LLM API、不联网。

如果 `examples/real_output/` 包含真实政策数据，请不要公开发布。

## 项目结构

```text
github_demo/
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

## Workflow

```text
schools.csv
  -> search_tasks.csv
  -> link_candidates.csv
  -> link_candidates_clean.csv
  -> evidence.csv
  -> extraction_tasks.csv
  -> policy_extractions.csv
  -> final_policy_view.csv
```

## 公开定位

这个仓库适合作为技术 proof of concept。它展示系统围绕可追踪 workflow 阶段和稳定数据契约构建，而生产数据、prompt、provider 适配器、完整抽取规则和下游增强能力仍然保留在私有版本中。
