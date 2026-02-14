"""Tests for the PyTorch Payload Injection workflow.

These tests validate the individual workflow steps without running
the full end-to-end pipeline. They require PyTorch and Fickling to
be installed.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT))

from src.models.prepare import SUPPORTED_ARCHITECTURES, create_sample_model, save_model


class TestModelPreparation:
    """Step 1: Prepare a PyTorch model file."""

    def test_create_sample_model(self):
        model = create_sample_model("mobilenet_v2", pretrained=False)
        assert model is not None
        assert hasattr(model, "forward")

    def test_create_model_unknown_architecture(self):
        with pytest.raises(ValueError, match="Unknown architecture"):
            create_sample_model("nonexistent_arch")

    def test_supported_architectures_not_empty(self):
        assert len(SUPPORTED_ARCHITECTURES) > 0

    def test_save_model(self, tmp_path):
        model = create_sample_model("squeezenet1_0", pretrained=False)
        output = save_model(model, tmp_path / "test_model.pt")
        assert output.exists()
        assert output.stat().st_size > 0


class TestModelWrapping:
    """Step 2: Wrap with PyTorchModelWrapper."""

    def test_wrap_valid_model(self, tmp_path):
        from src.injection.injector import wrap_model

        model = create_sample_model("squeezenet1_0", pretrained=False)
        model_path = save_model(model, tmp_path / "model.pt")
        wrapper = wrap_model(model_path)
        assert "PyTorch v1.3" in wrapper.formats

    def test_wrap_nonexistent_file(self):
        from src.injection.injector import wrap_model

        with pytest.raises(FileNotFoundError):
            wrap_model("/nonexistent/model.pt")


class TestInjection:
    """Step 4: Inject payload."""

    def test_insertion_injection(self, tmp_path):
        from src.injection.injector import inject_payload, wrap_model

        model = create_sample_model("squeezenet1_0", pretrained=False)
        model_path = save_model(model, tmp_path / "model.pt")
        wrapper = wrap_model(model_path)

        injected_path = inject_payload(
            wrapper=wrapper,
            payload="print('test_injection')",
            output_path=tmp_path / "injected.pt",
            strategy="insertion",
        )
        assert injected_path.exists()
        assert injected_path.stat().st_size > 0

    def test_invalid_strategy(self, tmp_path):
        from src.injection.injector import inject_payload, wrap_model

        model = create_sample_model("squeezenet1_0", pretrained=False)
        model_path = save_model(model, tmp_path / "model.pt")
        wrapper = wrap_model(model_path)

        with pytest.raises(ValueError, match="Unknown injection strategy"):
            inject_payload(
                wrapper=wrapper,
                payload="print('test')",
                output_path=tmp_path / "out.pt",
                strategy="invalid",
            )


class TestVerification:
    """Step 5: Verify detection."""

    def test_injected_file_detected(self, tmp_path):
        from src.analysis.verify import is_payload_detected
        from src.injection.injector import inject_payload, wrap_model

        model = create_sample_model("squeezenet1_0", pretrained=False)
        model_path = save_model(model, tmp_path / "model.pt")
        wrapper = wrap_model(model_path)

        injected_path = inject_payload(
            wrapper=wrapper,
            payload="print('malicious')",
            output_path=tmp_path / "injected.pt",
            strategy="insertion",
        )
        assert is_payload_detected(injected_path) is True

    def test_clean_file_not_detected(self, tmp_path):
        from src.analysis.verify import is_payload_detected

        model = create_sample_model("squeezenet1_0", pretrained=False)
        model_path = save_model(model, tmp_path / "clean_model.pt")
        assert is_payload_detected(model_path) is False
