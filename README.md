# MultiLabelAccord

**Detect duplicate labels, co-occurrence violations, and conflicting annotations.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Taxonomy constraints catch structural inconsistencies even without a trained model. Check explicit required co-label rules, mutually exclusive pairs, vocabulary and conflicting samples.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
multilabelaccord examples/clean.json
multilabelaccord examples/flagged.json --json
```

Or run without installing: `python multilabelaccord.py examples/clean.json`.

## Input contract

vocabulary: unique labels; records: id and labels string array; requires: pairs [label,required_label]; excludes: pairs [label,label]. Multiple records of same id may occur; inconsistent label sets are flagged. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from multilabelaccord import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
annotations: 2
unique_samples: 2
flagged_rows: 0
exit: 0
```
### Flagged fixture

```text
annotations: 2
unique_samples: 1
flagged_rows: 2
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Related projects

[cleanlab](https://github.com/cleanlab/cleanlab). Cleanlab estimates label quality from model predictions. This tool checks only explicit taxonomy and repeated annotations with no predictions.

## Limits

Flags are structural review candidates, not proof that human labels are incorrect.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
