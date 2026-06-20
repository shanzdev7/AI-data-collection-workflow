from __future__ import annotations

import argparse
import sys
from pathlib import Path


DEMO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = DEMO_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from policy_workflow_demo.step_runner import StepRunner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the public-safe data collection workflow demo.")
    parser.add_argument(
        "--config",
        default="configs/workflow_demo.json",
        help="Path to the demo workflow config, relative to github_demo unless absolute.",
    )
    parser.add_argument("--overwrite", action="store_true", help="Replace generated demo outputs.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = DEMO_ROOT / config_path

    runner = StepRunner(root=DEMO_ROOT, config_path=config_path, overwrite=args.overwrite)
    runner.run()

    print("Demo workflow completed.")
    print(f"Output directory: {runner.output_dir}")
    print("Final view: " + str(runner.path("final_policy_view.csv")))


if __name__ == "__main__":
    main()

