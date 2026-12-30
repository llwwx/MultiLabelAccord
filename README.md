<div align="center">

<img src="assets/banner.svg" alt="MultiLabelAccord · Detect duplicate labels, co-occurrence violations, and conflicting annotations." width="100%">

**Find missing ancestors before repairing a multi-label dataset.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/MultiLabelAccord/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

**One-minute check** · Python 3.11+ · Run from the checkout · Standard library only

A `pup` requires `dog`, which requires `animal`. This sample also contains `plant`. Adding every missing parent would violate an exclusion.

```bash
python multilabelaccord.py examples/ancestors.json --json
```

[Input](examples/ancestors.json) → [Full report](examples/ancestors.report.json) · `REVIEW` · exit `1`.

Reported `summary`

```json
{"annotations":1,"unique_samples":1,"flagged_rows":1,"blocked_rows":1}
```

## Which labels can be added together?

Set `follow_requires` to `true` to follow each `[child, required]` edge until no new label appears. In `details.issues[0]`, `missing_labels` is `["animal","dog"]` and `implied_exclusions` is `[["animal","plant"]]`. Inspect the second list before applying a correction. Repeated edges and cycles terminate. Each affected row contributes once to `blocked_rows`.

Omit the option for the direct checks. Both modes keep the original row numbers, starting at zero, and compare repeated IDs with their first label set. Neither edits source annotations.

## Why MultiLabelAccord?

- A child label lacks its parent.
- Exclusive classes co-occur.
- Repeated IDs disagree.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · flagged_rows" width="100%">

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python multilabelaccord.py examples/clean.json
python -m pip install .
multilabelaccord examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
multilabelaccord examples/flagged.json
```

<img src="assets/demo.svg" alt="MultiLabelAccord terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Taxonomy constraints catch structural inconsistencies even without a trained model. Check explicit required co-label rules, mutually exclusive pairs, vocabulary and conflicting samples.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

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

Expected summary

```json
{
  "annotations": 2,
  "unique_samples": 2,
  "flagged_rows": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
multilabelaccord examples/clean.json --json > report.json
```

## Input and output

vocabulary: unique labels; records: id and labels string array; requires: pairs [label,required_label]; excludes: pairs [label,label]. Multiple records of same id may occur; inconsistent label sets are flagged.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `vocabulary` | array (3) | array (3) |
| `requires` | array (1) | array (1) |
| `excludes` | array (1) | array (1) |
| `records` | array (2) | array (2) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `annotations` | `2` | `2` |
| `unique_samples` | `2` | `1` |
| `flagged_rows` | `0` | `2` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
multilabelaccord [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Flags are structural review candidates, not proof that human labels are incorrect.

## Related projects

[cleanlab](https://github.com/cleanlab/cleanlab). Cleanlab estimates label quality from model predictions. This tool checks only explicit taxonomy and repeated annotations with no predictions.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
