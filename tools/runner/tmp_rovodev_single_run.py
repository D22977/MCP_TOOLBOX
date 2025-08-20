#!/usr/bin/env python3
"""
Temporary one-shot runner to execute queued commands in tmp_rovodev_commands.json
and append results to tmp_rovodev_results.json, then exit.

This is created by Rovo Dev for a quick sandbox test and can be safely deleted.
"""

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
COMMANDS_PATH = ROOT / "tmp_rovodev_commands.json"
RESULTS_PATH = ROOT / "tmp_rovodev_results.json"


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
    # Ensure base files exist
    if not COMMANDS_PATH.exists():
        _write_json(COMMANDS_PATH, {"version": 1, "commands": []})
    if not RESULTS_PATH.exists():
        _write_json(RESULTS_PATH, {"version": 1, "results": []})

    data = _read_json(COMMANDS_PATH, {"version": 1, "commands": []})
    commands = data.get("commands") or []

    if not commands:
        print("[tmp_rovodev_single_run] No commands to execute. Exiting.")
        return

    results_data = _read_json(RESULTS_PATH, {"version": 1, "results": []})
    results_list = results_data.get("results") or []

    for item in commands:
        cmd_id = str(item.get("id") or datetime.utcnow().strftime("cmd_%Y%m%d%H%M%S%f"))
        cmd = str(item.get("cmd") or "")
        cwd = item.get("cwd")
        if not cmd:
            continue
        print(f"[tmp_rovodev_single_run] Executing {cmd_id}: {cmd}")
        res = execute_command(cmd_id, cmd, cwd)
        results_list.append(res)
        print(
            f"[tmp_rovodev_single_run] Done {cmd_id} rc={res['returncode']} bytes_out={len(res['stdout'])} bytes_err={len(res['stderr'])}"
        )

    # Clear the queue and persist results
    _write_json(COMMANDS_PATH, {"version": 1, "commands": []})
    _write_json(RESULTS_PATH, {"version": 1, "results": results_list})


if __name__ == "__main__":
    main()
