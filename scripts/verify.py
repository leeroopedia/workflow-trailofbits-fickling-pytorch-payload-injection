#!/usr/bin/env python3
"""Verify safety analysis detection of an injected model file.

Runs Fickling's static analysis against a model file and reports
whether the payload was detected.

Usage:
    python scripts/verify.py --model injected_model.pt
    python scripts/verify.py --model injected_model.pt --json-output results.json
    python scripts/verify.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.analysis.verify import SEVERITY_MAP, is_payload_detected, verify_detection  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Path to the model file to analyze",
    )
    parser.add_argument(
        "--verbosity",
        choices=sorted(SEVERITY_MAP),
        default="POSSIBLY_UNSAFE",
        help="Minimum severity to report (default: POSSIBLY_UNSAFE)",
    )
    parser.add_argument(
        "--json-output",
        type=str,
        default=None,
        help="Write JSON analysis results to this path",
    )
    args = parser.parse_args()

    results = verify_detection(
        model_path=args.model,
        verbosity=args.verbosity,
        json_output_path=args.json_output,
    )

    result_summary = results.to_string()
    if result_summary:
        print("\n--- Safety Analysis Results ---")
        print(result_summary)
        print("-------------------------------\n")

    detected = is_payload_detected(args.model)
    if detected:
        logger.info("RESULT: Payload detected by safety analysis")
    else:
        logger.warning("RESULT: Payload NOT detected")

    sys.exit(0 if detected else 1)


if __name__ == "__main__":
    main()
