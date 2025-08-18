#!/usr/bin/env python3
"""
RovoDev lightweight file-bridge Python runner.

Usage:
  1) In VS Code terminal, run:
       python tools/runner/tmp_rovodev_py_runner.py
  2) This runner watches tmp_rovodev_commands.json for queued commands.
  3) It executes each command in order and appends outputs to tmp_rovodev_results.json

Files:
  - tmp_rovodev_commands.json
    {"version": 1, "commands": [{"id": "cmd1", "cmd": "python <script.py>", "cwd": null}]}
  - tmp_rovodev_results.json
    {"version": 1, "results": [{"id": "cmd1", "returncode": 0, "stdout": "...", "stderr": "...", "started_at": "...", "ended_at": "..."}]}

This is a temporary helper; you can delete it anytime after use.
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
COMMANDS_PATH = ROOT / "tmp_rovodev_commands.json"
RESULTS_PATH = ROOT / "tmp_rovodev_results.json"
POLL_INTERVAL = 1.0  # seconds


def _read_json(path: Path, default: Dict[str, Any]) -> Dict[str, Any]:
    try:
        if not path.exists():
            return default
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path: Path, data: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp.replace(path)


def ensure_files():
    if not COMMANDS_PATH.exists():
        _write_json(COMMANDS_PATH, {"version": 1, "commands": []})
    if not RESULTS_PATH.exists():
        _write_json(RESULTS_PATH, {"version": 1, "results": []})


def execute_command(cmd_id: str, cmd: str, cwd: str | None = None) -> Dict[str, Any]:
    started_at = datetime.utcnow().isoformat() + "Z"
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd or str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        ended_at = datetime.utcnow().isoformat() + "Z"
        return {
            "id": cmd_id,
            "cmd": cmd,
            "cwd": cwd or str(ROOT),
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "started_at": started_at,
            "ended_at": ended_at,
        }
    except Exception as e:
        ended_at = datetime.utcnow().isoformat() + "Z"
        return {
            "id": cmd_id,
            "cmd": cmd,
            "cwd": cwd or str(ROOT),
            "returncode": -1,
            "stdout": "",
            "stderr": f"Runner exception: {e}",
            "started_at": started_at,
            "ended_at": ended_at,
        }


def main():
    print("[tmp_rovodev_py_runner] Watching for commands…")
    ensure_files()

    while True:
        # Read commands
        data = _read_json(COMMANDS_PATH, {"version": 1, "commands": []})
        commands = data.get("commands") or []
        if commands:
            # Process and then clear queue
            results_data = _read_json(RESULTS_PATH, {"version": 1, "results": []})
            results_list = results_data.get("results") or []

            for item in commands:
                cmd_id = str(item.get("id") or f"cmd_{int(time.time()*1000)}")
                cmd = str(item.get("cmd") or "")
                cwd = item.get("cwd")
                if not cmd:
                    continue
                print(f"[tmp_rovodev_py_runner] Executing {cmd_id}: {cmd}")
                res = execute_command(cmd_id, cmd, cwd)
                results_list.append(res)
                print(
                    f"[tmp_rovodev_py_runner] Done {cmd_id} rc={res['returncode']} bytes_out={len(res['stdout'])} bytes_err={len(res['stderr'])}"
                )

            # Clear commands and write results
            _write_json(COMMANDS_PATH, {"version": 1, "commands": []})
            _write_json(RESULTS_PATH, {"version": 1, "results": results_list})

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("[tmp_rovodev_py_runner] Stopped by user.")
