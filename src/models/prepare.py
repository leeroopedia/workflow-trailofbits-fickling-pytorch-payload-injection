"""Model preparation utilities.

Creates or loads PyTorch model files in supported formats for use as
injection targets. The primary supported format is PyTorch v1.3 (ZIP
archive containing data.pkl and tensor storage files).
"""

from __future__ import annotations

import logging
from pathlib import Path

import torch
import torchvision.models as models

logger = logging.getLogger(__name__)

# Mapping of architecture names to torchvision factory functions.
SUPPORTED_ARCHITECTURES = {
    "mobilenet_v2": models.mobilenet_v2,
    "resnet18": models.resnet18,
    "resnet50": models.resnet50,
    "squeezenet1_0": models.squeezenet1_0,
    "vgg11": models.vgg11,
    "alexnet": models.alexnet,
    "densenet121": models.densenet121,
}


def create_sample_model(
    architecture: str = "mobilenet_v2",
    pretrained: bool = False,
) -> torch.nn.Module:
    """Instantiate a torchvision model by architecture name.

    Args:
        architecture: Name of the model architecture. Must be a key in
            ``SUPPORTED_ARCHITECTURES``.
        pretrained: If ``True``, load pretrained weights from torchvision.

    Returns:
        An instance of the requested ``torch.nn.Module``.

    Raises:
        ValueError: If the architecture name is not recognized.
    """
    if architecture not in SUPPORTED_ARCHITECTURES:
        raise ValueError(
            f"Unknown architecture '{architecture}'. "
            f"Supported: {', '.join(sorted(SUPPORTED_ARCHITECTURES))}"
        )

    factory = SUPPORTED_ARCHITECTURES[architecture]
    weights = "DEFAULT" if pretrained else None
    logger.info("Creating model: %s (pretrained=%s)", architecture, pretrained)
    model = factory(weights=weights)
    model.eval()
    return model


def save_model(model: torch.nn.Module, output_path: str | Path) -> Path:
    """Save a PyTorch model to disk in v1.3 ZIP format.

    Args:
        model: The PyTorch model to save.
        output_path: Destination file path (typically ending in ``.pt``).

    Returns:
        The resolved ``Path`` to the saved file.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model, output_path)
    logger.info("Model saved to %s (%.2f MB)", output_path, output_path.stat().st_size / 1e6)
    return output_path


def prepare_model(
    architecture: str = "mobilenet_v2",
    pretrained: bool = False,
    output_path: str | Path = "output/original_model.pt",
) -> Path:
    """Create a sample model and save it to disk.

    This is a convenience function that combines :func:`create_sample_model`
    and :func:`save_model`.

    Args:
        architecture: Model architecture name.
        pretrained: Whether to use pretrained weights.
        output_path: Where to write the ``.pt`` file.

    Returns:
        Path to the saved model file.
    """
    model = create_sample_model(architecture=architecture, pretrained=pretrained)
    return save_model(model, output_path)
