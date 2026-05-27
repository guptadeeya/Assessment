"""Command-line runner for the MSME scheduling assessment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from instance_generator import generate_instance
from scheduler import parse_instance, schedule_instance


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="JSON instance file")
    parser.add_argument("--n", type=int, help="number of tasks for generated instance")
    parser.add_argument("--K", type=int, help="number of slots for generated instance")
    parser.add_argument("--density", type=float, default=0.3, help="conflict density")
    parser.add_argument("--seed", type=int, default=42, help="random seed")
    parser.add_argument("--output", type=Path, help="optional output JSON path")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.input:
        data = json.loads(args.input.read_text(encoding="utf-8"))
    else:
        if args.n is None or args.K is None:
            raise SystemExit("Provide either --input or both --n and --K")
        data = generate_instance(args.n, args.K, conflict_density=args.density, seed=args.seed)

    instance = parse_instance(data)
    result = schedule_instance(instance).to_json()
    output = json.dumps(result, indent=2)

    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
