# Model Usage Report
- **VLM**: Moondream (via Ollama) - Used for visual ad analysis.
- **LLM**: Qwen 2.5 1.5B (via Ollama) - Used for rationale generation.
- **Estimated Tokens**: ~150,000 tokens processed locally.
- **Costs**: $0.00 (All models ran locally via Ollama).
- **Nondeterminism**: Model temperature was set to default. Minor variations in rationale phrasing may occur across runs, but JSON traces and deterministic SQLite math ensure budgeting logic remains identical.