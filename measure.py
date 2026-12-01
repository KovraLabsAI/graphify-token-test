#!/usr/bin/env python3
"""Measure Graphify token savings on a real codebase.

Usage (run inside the repo you indexed with `graphify update .`):
  python3 measure.py tokens <src_dir>          # tokens of every .py file in <src_dir>
  python3 measure.py query "<question>" [--budget N]   # tokens of a graphify answer
  python3 measure.py all <src_dir>             # full table for a set of questions

Tokens are counted with tiktoken o200k_base, an approximation of Claude's tokenizer.
"""
import glob, json, re, subprocess, sys
import tiktoken

ENC = tiktoken.get_encoding("o200k_base")
QUESTIONS = [
    "how does authentication work",
    "what is the main entry point",
    "how are errors handled",
    "what connects the data layer to the api",
    "what are the core abstractions",
    "how does dependency injection resolve Depends",
]


def tok(text):
    return len(ENC.encode(text, disallowed_special=()))


def repo_tokens(src):
    files = glob.glob(f"{src}/**/*.py", recursive=True)
    return len(files), sum(tok(open(f, encoding="utf-8").read()) for f in files)


def graph_answer(question, budget=None):
    cmd = ["graphify", "query", question] + (["--budget", str(budget)] if budget else [])
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def main():
    mode = sys.argv[1]
    if mode == "tokens":
        n, t = repo_tokens(sys.argv[2])
        print(f"{t} tokens (o200k_base) in {n} files")
    elif mode == "query":
        budget = int(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else None
        out = graph_answer(sys.argv[2], budget)
        nodes = re.search(r"\| (\d+) nodes found", out)
        print(f"{tok(out)} tokens, {nodes.group(1) if nodes else '?'} nodes")
    elif mode == "all":
        n, full = repo_tokens(sys.argv[2])
        rows = []
        for q in QUESTIONS:
            g = tok(graph_answer(q))
            rows.append({"question": q, "answer_tokens": g, "x_vs_full_repo": round(full / g, 1)})
        print(json.dumps({"files": n, "full_repo_tokens": full, "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
