# Multi-modal media buying agent for the December 2026 Orchestrate challenge.

## Setup
1. Install Python 3.10+
2. Install dependencies: `pip install -r requirements.txt`
3. Ensure Ollama is running locally with the required models: `ollama run moondream` and `ollama run qwen2.5:1.5b`

## Reproduce Output
Run the following command from the repository root:
`python code/main.py`
This will generate `output.csv` in the root directory.

## Architecture & Evaluator
- `main.py`: The core decision engine.
- `evidence.py`: SQLite data retrieval (strictly filtered by `as_of` date to prevent leakage).
- `performance.py`: Deterministic math (CPA, Net Value, Block Bookings).
- `creative.py`: Ollama VLM/LLM integration.
- `evaluation/main.py`: Evaluator that validates schema, completeness, and budget compliance against `marketing_requests.csv`.