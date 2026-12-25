"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "MultiLabelAccord"
TAGLINE = "Detect duplicate labels, co-occurrence violations, and conflicting annotations."


def analyze(data, base_dir):
    vocab = data["vocabulary"]
    if (
        not isinstance(vocab, list)
        or any(not isinstance(v, str) or not v for v in vocab)
        or len(set(vocab)) != len(vocab)
    ):
        raise ValueError("invalid vocabulary")
    vs = set(vocab)

    def rules(k):
        rr = data.get(k, [])
        if not isinstance(rr, list):
            raise ValueError("invalid rules")
        for p in rr:
            if (
                not isinstance(p, list)
                or len(p) != 2
                or any(not isinstance(x, str) or x not in vs for x in p)
            ):
                raise ValueError("invalid label rule")
        return rr

    req = rules("requires")
    exc = rules("excludes")
    rr = rows(data, "records")
    previous = {}
    issues = []
    for i, r in enumerate(rr):
        k = r["id"]
        ls = r["labels"]
        if (
            not isinstance(k, str)
            or not k
            or not isinstance(ls, list)
            or any(not isinstance(x, str) for x in ls)
        ):
            raise ValueError("invalid annotation")
        s = set(ls)
        flags = []
        if len(s) != len(ls):
            flags.append("duplicate_label")
        if s - vs:
            flags.append("unknown_label")
        for a, b in req:
            if a in s and b not in s:
                flags.append(f"requires:{a}->{b}")
        for a, b in exc:
            if a in s and b in s:
                flags.append(f"excludes:{a},{b}")
        if k in previous and previous[k] != s:
            flags.append("conflicting_annotation")
        previous.setdefault(k, s)
        if flags:
            issues.append({"row": i, "id": k, "flags": sorted(set(flags))})
    return report(
        not issues,
        {"annotations": len(rr), "unique_samples": len(previous), "flagged_rows": len(issues)},
        {"issues": issues},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
