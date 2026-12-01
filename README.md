# Graphify token test

Reproduces the Kovra Labs test of Graphify's token-savings claim on a real codebase.

- **Tool:** graphifyy 0.9.124
- **Corpus:** FastAPI 0.165.0 source (`fastapi/` package, 54 `.py` files)
- **Token counter:** tiktoken `o200k_base`, an approximation of Claude's tokenizer

## Run

```bash
./run.sh
```

Requires Python 3.11+, `uv` and `pip`. No API key: Graphify parses code with tree-sitter, no LLM.

## Results (2026-12-01)

| Measure | Value |
|---|---|
| Repo size | 176,110 tokens in 54 files |
| Graph build (`graphify update .`) | 2.5s, 1,078 nodes, 3,153 edges, no LLM |
| `graphify benchmark` | 52.4x fewer tokens per query |
| Top benchmark score | 194.8x on "what are the core abstractions": 4 nodes, 197 tokens |
| "how does dependency injection resolve Depends", default budget | truncated to 74 of 263 nodes, `solve_dependencies()` not included |
| Same question, `--budget 7276` | 37,104 tokens: 4.7x vs the whole repo |

The benchmark compares each answer with reading **the entire repo for every question**. A real
agent reads a few files, so the practical saving per question is smaller and depends on the task.

The "71.5x fewer tokens per query" figure appears in the README of graphifyy 0.1.14–0.4.10
(April 2026, measured on a 52-file mix of repos, papers and images). It is not in 0.9.124.

## Bug we hit

The first version of `run.sh` stopped right after the Depends query. `grep -c` prints `0` and
exits with status 1 when nothing matches, and `set -euo pipefail` treats that as a failure.
Fixed with `|| true` on that line.

## Files

- `run.sh`: install, download FastAPI, build the graph, run every measurement.
- `measure.py`: token counts for the repo, single answers and a question set.
