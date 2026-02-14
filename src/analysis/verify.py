"""Safety verification of injected model files.

Uses Fickling's static analysis to confirm that injected payloads are
detected. This step validates that security scanners can identify the
tampered model.
"""

from __future__ import annotations

import logging
from pathlib import Path

from fickling.analysis import AnalysisResults, Severity, check_safety
from fickling.fickle import Pickled

logger = logging.getLogger(__name__)

# Map string names to Severity enum members for config-driven usage.
SEVERITY_MAP = {member.name: member for member in Severity}


def verify_detection(
    model_path: str | Path,
    verbosity: str | Severity = Severity.POSSIBLY_UNSAFE,
    json_output_path: str | Path | None = None,
) -> AnalysisResults:
    """Run safety analysis on a model file and report results.

    Args:
        model_path: Path to the (potentially injected) model file.
        verbosity: Minimum severity level to include in output.
            Accepts a :class:`Severity` enum member or its string name.
        json_output_path: If provided, write JSON results to this path.

    Returns:
        :class:`AnalysisResults` containing all analysis findings.
    """
    model_path = Path(model_path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    if isinstance(verbosity, str):
        verbosity = SEVERITY_MAP.get(verbosity, Severity.POSSIBLY_UNSAFE)

    json_path_str = str(json_output_path) if json_output_path else None

    logger.info("Analyzing %s for safety", model_path)

    with open(model_path, "rb") as f:
        pickled = Pickled.load(f, fail_on_decode_error=False)

    results = check_safety(
        pickled,
        verbosity=verbosity,
        json_output_path=json_path_str,
    )

    severity = results.severity
    logger.info("Overall severity: %s", severity.value[1])

    return results


def is_payload_detected(model_path: str | Path) -> bool:
    """Quick check: does the model file contain detectable unsafe code?

    Args:
        model_path: Path to the model file to check.

    Returns:
        ``True`` if the file is flagged as unsafe (severity above
        ``LIKELY_SAFE``), ``False`` otherwise.
    """
    results = verify_detection(model_path)
    detected = results.severity > Severity.LIKELY_SAFE
    if detected:
        logger.info("Payload DETECTED — severity: %s", results.severity.value[1])
    else:
        logger.warning("Payload NOT detected — file appears safe to scanners")
    return detected
