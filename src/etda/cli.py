from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from etda.doctor import check_dependencies
from etda.pipeline import analyze_file, inspect_file


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            return _doctor(args)
        if args.command == "inspect":
            return _inspect(args)
        if args.command == "analyze":
            return _analyze(args)
        parser.print_help()
        return 2
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="etda",
        description="Zero-config engineering test data cleaning, analysis, and reporting.",
    )
    subcommands = parser.add_subparsers(dest="command")

    doctor = subcommands.add_parser("doctor", help="Check optional scientific dependencies.")
    doctor.add_argument("--json", action="store_true")

    inspect = subcommands.add_parser("inspect", help="Inspect channels and first-pass findings.")
    inspect.add_argument("csv", type=Path)
    inspect.add_argument("--json", action="store_true")

    analyze = subcommands.add_parser("analyze", help="Analyze a raw CSV and write reports.")
    analyze.add_argument("csv", type=Path)
    analyze.add_argument("--out", type=Path, required=True)
    analyze.add_argument("--pdf", action="store_true", help="Also write PDF report.")
    analyze.add_argument("--overwrite", action="store_true")
    analyze.add_argument("--json", action="store_true")
    return parser


def _doctor(args: argparse.Namespace) -> int:
    statuses = check_dependencies()
    if args.json:
        print(json.dumps([status.as_dict() for status in statuses], indent=2))
    else:
        for status in statuses:
            marker = "ok" if status.available else "missing"
            print(f"{marker:7} {status.name}: {status.purpose}")
    return 0


def _inspect(args: argparse.Namespace) -> int:
    result = inspect_file(args.csv)
    if args.json:
        print(json.dumps(result.as_dict(), indent=2))
    else:
        print(f"Source: {result.dataset.source}")
        print(f"Samples: {len(result.dataset.time)}")
        print(f"Time channel: {result.dataset.time_name or 'sample index'}")
        print("Channels:")
        for stat in result.stats:
            print(
                f"- {stat.channel}: {stat.kind}, min={_fmt(stat.minimum)}, "
                f"max={_fmt(stat.maximum)}, anomalies={stat.anomaly_count}"
            )
    return 0


def _analyze(args: argparse.Namespace) -> int:
    result, artifacts = analyze_file(
        args.csv,
        args.out,
        pdf=args.pdf,
        overwrite=args.overwrite,
    )
    if args.json:
        print(json.dumps({"summary": result.as_dict(), "artifacts": artifacts.as_dict()}, indent=2))
    else:
        print(f"Analyzed: {args.csv}")
        print(f"Output: {artifacts.output_dir}")
        print(f"Channels: {len(result.stats)}")
        print(f"Anomalies: {len(result.anomalies)}")
        print(f"Report: {artifacts.report_html}")
    return 0


def _fmt(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.6g}"


if __name__ == "__main__":
    raise SystemExit(main())
