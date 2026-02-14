# PyTorch Payload Injection with Fickling

> Inject Python code payloads into PyTorch model files to demonstrate pickle deserialization vulnerabilities and benchmark security scanner detection.

## Overview

### What is this?

This workflow uses [Fickling](https://github.com/trailofbits/fickling) (by Trail of Bits) to inject arbitrary Python code into PyTorch model files. When someone loads the tampered model with `torch.load()`, the injected code executes automatically — demonstrating a fundamental security risk in Python's pickle serialization format that underpins PyTorch model storage.

### Why use this?

PyTorch models are serialized using Python's `pickle` module, which can execute arbitrary code during deserialization. This makes model files a potential vector for supply-chain attacks in ML pipelines. Security teams need a reliable way to:

- Create proof-of-concept malicious models for authorized penetration testing
- Generate test datasets to benchmark and validate pickle scanning tools
- Demonstrate deserialization risks to stakeholders and development teams

Without this workflow, researchers would need to manually craft pickle bytecode or reverse-engineer the serialization format — a tedious and error-prone process.

### When to use this?

Use this workflow when you have **explicit authorization** to perform security testing on ML infrastructure. Typical scenarios include:

- **Red team exercises** targeting ML model serving pipelines
- **Scanner benchmarking** — generating known-malicious models to test detection tools
- **Security training** — demonstrating pickle deserialization risks in workshops
- **Compliance testing** — verifying that model loading controls reject tampered files

**Example use cases:**
- Inject a benign marker (`print('tampered')`) to verify that a model registry rejects modified files
- Create test corpora of injected models at different severity levels for scanner evaluation
- Demonstrate to an engineering team how `torch.load()` can execute arbitrary code

---

## Quick Start

### Prerequisites

- Python 3.10+
- PyTorch 2.0+ (CPU is sufficient — no GPU required)
- ~500 MB disk space for torchvision model weights

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-trailofbits-fickling-pytorch-payload-injection.git
cd workflow-trailofbits-fickling-pytorch-payload-injection
pip install -r requirements.txt
```

### Basic Usage

Run the full workflow with default settings (creates a MobileNetV2 model, injects a print payload, and verifies detection):

```bash
python scripts/run_workflow.py
```

Or with custom options:

```bash
python scripts/run_workflow.py \
    --architecture resnet18 \
    --payload "print('security test marker')" \
    --strategy insertion \
    --output output/injected_resnet.pt
```

---

## Project Structure

```
workflow-trailofbits-fickling-pytorch-payload-injection/
├── README.md
├── requirements.txt
├── config/
│   └── default.yaml            # Default workflow parameters
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── prepare.py          # Model creation and saving (Step 1)
│   ├── injection/
│   │   ├── __init__.py
│   │   └── injector.py         # Model wrapping and payload injection (Steps 2-4)
│   └── analysis/
│       ├── __init__.py
│       └── verify.py           # Safety analysis and detection verification (Step 5)
├── scripts/
│   ├── run_workflow.py          # Full end-to-end workflow
│   ├── prepare_model.py         # Standalone model preparation
│   ├── inject.py                # Standalone payload injection
│   └── verify.py                # Standalone safety verification
└── tests/
    └── test_workflow.py         # Unit tests for each workflow step
```

**Why this structure?** The workflow has three distinct phases — model preparation, injection, and verification — each with different dependencies and usage patterns. Separating them into `src/models/`, `src/injection/`, and `src/analysis/` allows each step to be used independently (via dedicated scripts) or composed together (via `run_workflow.py`). This mirrors the security testing workflow where analysts often need to repeat individual steps with different parameters.

---

## Configuration

The workflow can be configured via `config/default.yaml` or command-line arguments. CLI arguments always override config file values.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model.architecture` | Torchvision model name | `mobilenet_v2` |
| `model.pretrained` | Use pretrained weights | `false` |
| `model.output_path` | Path to save the base model | `output/original_model.pt` |
| `payload.code` | Python code string to inject | `print('[PAYLOAD] ...')` |
| `injection.strategy` | `insertion` or `combination` | `insertion` |
| `injection.output_path` | Path for the injected model | `output/injected_model.pt` |
| `verification.enabled` | Run safety analysis after injection | `true` |
| `verification.verbosity` | Minimum severity to report | `POSSIBLY_UNSAFE` |

---

## Detailed Usage

### Step-by-Step Guide

#### Step 1: Prepare a Model

Create a sample model or point to an existing `.pt` file:

```bash
# Create a new model
python scripts/prepare_model.py --architecture mobilenet_v2 --output output/model.pt

# Or use an existing model file — skip to Step 2
```

#### Step 2–4: Inject a Payload

```bash
python scripts/inject.py \
    --model output/model.pt \
    --payload "print('security_test_marker')" \
    --strategy insertion \
    --output output/injected.pt
```

**Injection strategies:**

| Strategy | How it works | Trade-offs |
|----------|-------------|------------|
| `insertion` | Modifies pickle bytecode inside the ZIP archive, adding `exec` opcodes | Preserves original model type; does NOT bypass weights-based unpicklers |
| `combination` | Wraps model in a `BaseInjection` class whose `__reduce__` returns `(eval, (payload,))` | Changes top-level object type; preserves `forward()` pass |

#### Step 5: Verify Detection

```bash
python scripts/verify.py --model output/injected.pt
```

The verifier reports Fickling's severity classification:

| Severity | Meaning |
|----------|---------|
| `LIKELY_SAFE` | No unsafe operations detected |
| `POSSIBLY_UNSAFE` | Potential risk identified |
| `SUSPICIOUS` | Unusual patterns found |
| `LIKELY_UNSAFE` | Probable malicious content |
| `LIKELY_OVERTLY_MALICIOUS` | Strong indicators of malice |
| `OVERTLY_MALICIOUS` | Definite malicious payload |

A properly injected model should be classified as `OVERTLY_MALICIOUS`.

### Advanced Options

```bash
# Use combination strategy
python scripts/run_workflow.py --strategy combination

# Skip verification
python scripts/run_workflow.py --skip-verify

# Export analysis as JSON
python scripts/run_workflow.py --json-output results.json

# Force processing of non-standard formats
python scripts/run_workflow.py --model legacy_model.pt --force

# Use a config file with all settings
python scripts/run_workflow.py --config config/default.yaml
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

The project uses standard Python conventions:
- Type hints on all function signatures
- Module and function docstrings
- `logging` for operational messages (not `print`)

---

## References

- [Fickling repository](https://github.com/trailofbits/fickling) — the underlying pickle analysis and injection toolkit
- [Never a Dill Moment](https://blog.trailofbits.com/2021/03/15/never-a-dill-moment-exploiting-machine-learning-pickle-files/) — Trail of Bits blog post on pickle exploitation
- [DEF CON AI Village Talk](https://www.youtube.com/watch?v=bZ0m_H_dEJI) — presentation on ML model security
- [PyTorch serialization docs](https://pytorch.org/docs/stable/notes/serialization.html) — PyTorch model saving/loading

---

## License

MIT
