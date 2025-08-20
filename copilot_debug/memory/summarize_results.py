#!/usr/bin/env python3
from __future__ import annotations
import json
import sys
from pathlib import Path
from datetime import datetime

# project-scoped memory writer
try:
    from copilot_debug.memory.update_project_memory import main_progress_update
    MEMORY_AVAILABLE = True
except Exception:
    MEMORY_AVAILABLE = False

ROOT = Path(__file__).resolve().parents[2]
RESULTS_PATH = ROOT / "tmp_rovodev_results.json"


def load_results() -> list[dict]:
    try:
        data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        return list(data.get("results") or [])
    except Exception:
        return []


def summarize(ids: list[str]) -> tuple[str, list[str]]:
    results = load_results()
    index = {r.get("id"): r for r in results}

    lines: list[str] = []
    ok = 0
    total = 0
    for i in ids:
        total += 1
        r = index.get(i)
        if not r:
            lines.append(f"- {i}: not found")
            continue
        rc = r.get("returncode")
        status = "OK" if rc == 0 else f"ERR(rc={rc})"
        if rc == 0:
            ok += 1
        lines.append(f"- {i}: {status}")
    summary = f"Crash-auto summary: {ok}/{total} OK"
    return summary, lines


def main(argv: list[str]) -> int:
    ids = argv[1:] if len(argv) > 1 else []
    if not ids:
        # default expected ids now include sanity
        ids = [
            "crash_auto_sanity",
            "crash_auto_timeout",
            "crash_auto_stderr",
            "crash_auto_nonzero",
        ]
    summary, lines = summarize(ids)

    print(summary)
    for ln in lines:
        print(ln)

    if MEMORY_AVAILABLE:
        try:
            main_progress_update(summary, lines)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
