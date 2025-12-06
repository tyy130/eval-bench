# Eval-Bench

A robust, extensible Python-based evaluation benchmark for AI models. It tests for hallucinations, safety violations, and logic failures using both static datasets and dynamic trap generators.

## Features

- **Dynamic Traps**: Generates infinite variations of math fallacies, anachronisms, and logic puzzles.
- **Advanced Guardrails**: Includes PII detection, toxicity checks, gibberish detection (entropy), and refusal consistency validation.
- **Extensible Architecture**: Modular design with abstract base classes for easy addition of new LLMs, traps, and validators.
- **Detailed Reporting**: Generates CSV reports with pass/fail status and detailed failure reasons.

## Structure

- `core/`: Abstract base classes and interfaces.
- `scripts/`: Benchmark runner (`run_benchmark.py`).
- `guardrails/`: Modular validator system (`standard` and `advanced`).
- `traps/`: Dynamic trap generators.
- `data/`: Static trap definitions (`traps.json`).

## Setup

1. Create a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the benchmark using the provided script:

```bash
python scripts/run_benchmark.py
```

Or use the VS Code Task: **Run Benchmark**.

Results will be saved to `data/results/eval_run.csv` and logs to `eval_bench.log`.
