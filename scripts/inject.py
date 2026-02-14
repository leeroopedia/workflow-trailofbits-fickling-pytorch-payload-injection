#!/usr/bin/env python3
"""Inject a payload into an existing PyTorch model file.

Wraps the model with Fickling's PyTorchModelWrapper and injects a Python
code payload using either the insertion or combination strategy.

Usage:
    python scripts/inject.py --model model.pt --payload "print('pwned')"
    python scripts/inject.py --model model.pt --payload "print('test')" --strategy combination
    python scripts/inject.py --model model.pt --payload "print('test')" --output injected.pt
    python scripts/inject.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.injection.injector import inject_payload, wrap_model  # noqa: E402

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
        help="Path to the input PyTorch model file",
    )
    parser.add_argument(
        "--payload",
        type=str,
        required=True,
        help="Python code string to inject",
    )
    parser.add_argument(
        "--strategy",
        choices=["insertion", "combination"],
        default="insertion",
        help="Injection strategy (default: insertion)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/injected_model.pt",
        help="Output path for the injected model (default: output/injected_model.pt)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the original model file",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force processing of unsupported formats",
    )
    args = parser.parse_args()

    wrapper = wrap_model(args.model, force=args.force)
    injected_path = inject_payload(
        wrapper=wrapper,
        payload=args.payload,
        output_path=args.output,
        strategy=args.strategy,
        overwrite=args.overwrite,
    )
    logger.info("Injected model written to: %s", injected_path)


if __name__ == "__main__":
    main()
