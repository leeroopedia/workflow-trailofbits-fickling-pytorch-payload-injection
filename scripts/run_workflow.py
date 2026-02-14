#!/usr/bin/env python3
"""Run the full PyTorch payload injection workflow.

Executes all five steps end-to-end:
  1. Prepare a PyTorch model file
  2. Wrap it with PyTorchModelWrapper and validate the format
  3. Define a payload (from config or CLI)
  4. Inject the payload using the chosen strategy
  5. Verify that safety analysis detects the injection

Usage:
    python scripts/run_workflow.py
    python scripts/run_workflow.py --config config/default.yaml
    python scripts/run_workflow.py --payload "print('pwned')" --strategy combination
    python scripts/run_workflow.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import yaml

# Ensure the project root is on sys.path so ``src`` is importable.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.analysis.verify import is_payload_detected, verify_detection  # noqa: E402
from src.injection.injector import inject_payload, wrap_model  # noqa: E402
from src.models.prepare import prepare_model  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str | Path) -> dict:
    """Load a YAML configuration file."""
    with open(config_path) as f:
        return yaml.safe_load(f)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--architecture",
        type=str,
        default=None,
        help="Torchvision model architecture (e.g., mobilenet_v2, resnet18)",
    )
    parser.add_argument(
        "--pretrained",
        action="store_true",
        default=None,
        help="Use pretrained weights",
    )
    parser.add_argument(
        "--model-path",
        type=str,
        default=None,
        help="Path to an existing model file (skip model preparation)",
    )
    parser.add_argument(
        "--payload",
        type=str,
        default=None,
        help="Python code to inject as the payload",
    )
    parser.add_argument(
        "--strategy",
        choices=["insertion", "combination"],
        default=None,
        help="Injection strategy: 'insertion' or 'combination'",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output path for the injected model file",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="Overwrite the original model file",
    )
    parser.add_argument(
        "--skip-verify",
        action="store_true",
        default=False,
        help="Skip the safety verification step",
    )
    parser.add_argument(
        "--json-output",
        type=str,
        default=None,
        help="Path to write JSON analysis results",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Force processing of unsupported model formats",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # ── Load configuration ──────────────────────────────────────────
    config_path = args.config or _PROJECT_ROOT / "config" / "default.yaml"
    if Path(config_path).exists():
        cfg = load_config(config_path)
    else:
        cfg = {}

    model_cfg = cfg.get("model", {})
    payload_cfg = cfg.get("payload", {})
    injection_cfg = cfg.get("injection", {})
    verify_cfg = cfg.get("verification", {})

    # CLI arguments override config values.
    architecture = args.architecture or model_cfg.get("architecture", "mobilenet_v2")
    pretrained = args.pretrained if args.pretrained is not None else model_cfg.get("pretrained", False)
    model_path = args.model_path or model_cfg.get("output_path", "output/original_model.pt")
    payload = args.payload or payload_cfg.get("code", "print('[PAYLOAD] Model file has been tampered with')")
    strategy = args.strategy or injection_cfg.get("strategy", "insertion")
    output_path = args.output or injection_cfg.get("output_path", "output/injected_model.pt")
    overwrite = args.overwrite or injection_cfg.get("overwrite", False)
    skip_verify = args.skip_verify or not verify_cfg.get("enabled", True)
    json_output = args.json_output or verify_cfg.get("json_output_path")
    verbosity = verify_cfg.get("verbosity", "POSSIBLY_UNSAFE")

    logger.info("=" * 60)
    logger.info("PyTorch Payload Injection Workflow")
    logger.info("=" * 60)

    # ── Step 1: Prepare model ───────────────────────────────────────
    model_path = Path(model_path)
    if model_path.exists() and args.model_path:
        logger.info("Step 1: Using existing model file: %s", model_path)
    else:
        logger.info("Step 1: Preparing model (%s)", architecture)
        model_path = prepare_model(
            architecture=architecture,
            pretrained=pretrained,
            output_path=model_path,
        )

    # ── Step 2: Wrap with PyTorchModelWrapper ───────────────────────
    logger.info("Step 2: Wrapping model with PyTorchModelWrapper")
    wrapper = wrap_model(model_path, force=args.force)

    # ── Step 3: Define payload ──────────────────────────────────────
    logger.info("Step 3: Payload defined: %s", payload[:80])

    # ── Step 4: Inject payload ──────────────────────────────────────
    logger.info("Step 4: Injecting payload (strategy=%s)", strategy)
    injected_path = inject_payload(
        wrapper=wrapper,
        payload=payload,
        output_path=output_path,
        strategy=strategy,
        overwrite=overwrite,
    )

    # ── Step 5: Verify detection ────────────────────────────────────
    if skip_verify:
        logger.info("Step 5: Verification skipped (--skip-verify)")
    else:
        logger.info("Step 5: Verifying payload detection")
        results = verify_detection(
            injected_path,
            verbosity=verbosity,
            json_output_path=json_output,
        )
        detected = results.severity.value[0] > 0
        result_summary = results.to_string()
        if result_summary:
            print("\n--- Safety Analysis Results ---")
            print(result_summary)
            print("-------------------------------\n")

        if detected:
            logger.info("Payload successfully detected by safety analysis")
        else:
            logger.warning("Payload was NOT detected — review scanner configuration")

    logger.info("=" * 60)
    logger.info("Workflow complete. Injected model: %s", injected_path)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
