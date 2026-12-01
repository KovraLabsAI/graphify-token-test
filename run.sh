#!/usr/bin/env bash
# Reproduce the Kovra Labs Graphify test (FastAPI 0.165.0 source, graphifyy 0.9.124).
set -euo pipefail
uv tool install graphifyy==0.9.124
pip install tiktoken
pip download --no-deps --no-binary :all: fastapi==0.165.0 -d .
tar xzf fastapi-0.165.0.tar.gz
mkdir -p repo && cp -r fastapi-0.165.0/fastapi repo/ && cd repo
find fastapi -name '*.py' | wc -l                        # 54
python3 ../measure.py tokens fastapi                     # repo size in tokens
time graphify update .                                   # build the code graph, no LLM
graphify benchmark                                       # graphify's own number
graphify query "what are the core abstractions"          # its best benchmark score
graphify query "how does dependency injection resolve Depends" | grep -c solve_dependencies || true  # grep -c exits 1 on 0 matches
python3 ../measure.py query "how does dependency injection resolve Depends" --budget 7276
python3 ../measure.py all fastapi
