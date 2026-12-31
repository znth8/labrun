"""Command-line entry point for LABRUN research packages."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import MAX_RECORD_BYTES, build_package, validate_record


def main() -> int:
    parser = argparse.ArgumentParser(description="Build offline, traceable LABRUN evidence-review artifacts.")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("record", type=Path)
    build = sub.add_parser("build")
    build.add_argument("record", type=Path)
    build.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        payload = args.record.read_bytes()
        if len(payload) > MAX_RECORD_BYTES:
            raise ValueError("record_size_limit")
        data = json.loads(payload.decode("utf-8"))
        if args.command == "validate":
            normalized = validate_record(data)
            print(json.dumps({"valid": True, "research_id": normalized["research_id"]}, indent=2))
        else:
            result = build_package(data, args.output)
            print(json.dumps(result, indent=2))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.exit(2, f"LABRUN_ERROR: {type(exc).__name__}: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
