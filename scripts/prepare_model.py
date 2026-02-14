#!/usr/bin/env python3
"""Prepare a PyTorch model file for injection.

Creates a sample torchvision model and saves it in PyTorch v1.3 format.

Usage:
    python scripts/prepare_model.py
    python scripts/prepare_model.py --architecture resnet18 --output models/resnet.pt
    python scripts/prepare_model.py --pretrained --output models/mobilenet_pretrained.pt
    python scripts/prepare_model.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.models.prepare import SUPPORTED_ARCHITECTURES, prepare_model  # noqa: E402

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
        "--architecture",
        type=str,
        default="mobilenet_v2",
        choices=sorted(SUPPORTED_ARCHITECTURES),
        help="Torchvision model architecture (default: mobilenet_v2)",
    )
    parser.add_argument(
        "--pretrained",
        action="store_true",
        help="Download and use pretrained weights",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/original_model.pt",
        help="Output file path (default: output/original_model.pt)",
    )
    args = parser.parse_args()

    path = prepare_model(
        architecture=args.architecture,
        pretrained=args.pretrained,
        output_path=args.output,
    )
    logger.info("Done. Model saved to: %s", path)


if __name__ == "__main__":
    main()
