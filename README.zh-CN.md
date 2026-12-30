<div align="center">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/MultiLabelAccord/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="MultiLabelAccord · 补齐父标签，为什么反而冲突？" width="100%">

**补标前逐级追踪缺失的父标签，找出互斥组合和同一样本的标注分歧。**

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

## 一分钟试跑

样本同时标了 `pup` 和 `plant`。由 `pup` 补出 `dog` 再补 `animal`，会与已有的 `plant` 互斥。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python multilabelaccord.py examples/ancestors.json --json
```

[输入](examples/ancestors.json) → [完整报告](examples/ancestors.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="第 0 行已有 pup 和 plant。沿依赖关系补出 dog、animal 后，animal 和 plant 将同时出现。" width="100%">

> 先回看 s1 的两个原始标签，再决定是否补上级标签。报告会保留原标注。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

```json
{"annotations":1,"unique_samples":1,"flagged_rows":1,"blocked_rows":1}
```

</details>

## 哪些标签不能一起补？

设 `follow_requires: true` 后，沿 `[子标签, 必需标签]` 逐层查找，直到没有新标签。`details.issues[0]` 中的 `missing_labels` 为 `["animal","dog"]`，`implied_exclusions` 为 `[["animal","plant"]]`。补标前先查第二项。循环依赖和重复规则都能终止，每行最多计入一次 `blocked_rows`。

省略该字段时按直接规则检查。两种模式都从第 0 行编号，重复 ID 与第一次出现的标签集合比较，保留原始标注。

## 为什么用 MultiLabelAccord

- 子标签缺少父标签。
- 互斥类别同时出现。
- 同一编号的多份标注不一致。

## 工作原理

只用标注和标签规则即可检查分类结构。逐条定位缺失的必需标签、共现的互斥标签和词表外标签，再核对同一编号的多次标注是否一致。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python multilabelaccord.py examples/clean.json
python -m pip install .
multilabelaccord examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
multilabelaccord examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="MultiLabelAccord 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from multilabelaccord import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["records"][0]["labels"] = ["dog"]
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "annotations": 2,
  "unique_samples": 2,
  "flagged_rows": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
multilabelaccord examples/clean.json --json > report.json
```

## 输入与输出

`vocabulary` 中的标签必须是互不重复的非空字符串。`requires` 和 `excludes` 的每项由两个词表中的标签组成。`records` 的每项包含字符串 `id` 和字符串数组 `labels`。同一 `id` 可以出现多次，标签集合不一致时会触发复核。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `vocabulary` | 数组 (3) | 数组 (3) |
| `requires` | 数组 (1) | 数组 (1) |
| `excludes` | 数组 (1) | 数组 (1) |
| `records` | 数组 (2) | 数组 (2) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `annotations` | `2` | `2` |
| `unique_samples` | `2` | `1` |
| `flagged_rows` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
multilabelaccord [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

只验证显式规则，不判断真实类别。

## 相关项目

[cleanlab](https://github.com/cleanlab/cleanlab) 用模型预测估计标签质量。MultiLabelAccord 只需显式的标签约束和重复标注记录，不依赖模型预测。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
