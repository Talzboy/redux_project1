from __future__ import annotations

import argparse
from pprint import pprint

from redix.benchmarks.scenarios import default_scenarios
from redix.config import BenchmarkConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Redix benchmark scaffold")
    parser.add_argument(
        "command",
        choices=["benchmark-plan"],
        help="Inspect the current benchmark configuration and scenario set.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    config = BenchmarkConfig()

    if args.command == "benchmark-plan":
        pprint(
            {
                "dataset_root": str(config.dataset_root),
                "warmup_iterations": config.warmup_iterations,
                "measured_iterations": config.measured_iterations,
                "concurrency_levels": config.concurrency_levels,
                "scenarios": [scenario.name for scenario in default_scenarios(config)],
            }
        )


if __name__ == "__main__":
    main()
