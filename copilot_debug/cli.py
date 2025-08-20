from __future__ import annotations
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from .core import ensure_project_dir, build_source_index, save_acli_config, queue_runner_test

# Optional: project memory progress updates (project-scoped DB)
try:
    from copilot_debug.memory.update_project_memory import main_progress_update
    MEMORY_AVAILABLE = True
except Exception:
    MEMORY_AVAILABLE = False


ROOT = Path(__file__).resolve().parents[1]
COMMANDS_PATH = ROOT / "tmp_rovodev_commands.json"
RESULTS_PATH = ROOT / "tmp_rovodev_results.json"
RUNNER_PATH = ROOT / "tools" / "runner" / "tmp_rovodev_single_run.py"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="rovodev", description="RovoDev CLI (Python)")
    sub = p.add_subparsers(dest="command")

    p_rd = sub.add_parser("rovodev", help="RovoDev operations")
    sub_rd = p_rd.add_subparsers(dest="subcommand")

    p_run = sub_rd.add_parser("run", help="Ensure project, index optional source, queue runner test")
    p_run.add_argument("--source", dest="source", default=None, help="Path to acLISANBOX root to index")

    p_exec = sub_rd.add_parser("exec", help="Execute queued commands via one-shot runner and summarize results")
    p_exec.add_argument("--dry-run", action="store_true", help="Do not execute, only print planned action")

    p_crash = sub_rd.add_parser("crash-test", help="Queue a command designed to time out or fail (for safe runner test)")
    p_crash.add_argument("--mode", choices=["timeout", "stderr", "nonzero"], default="timeout")

    p_crash_auto = sub_rd.add_parser("crash-auto", help="Queue crash-tests then auto-exec and record summary")
    p_crash_auto.add_argument("--mode", choices=["timeout", "stderr", "nonzero", "all"], default="all")
    p_crash_auto.add_argument("--dry-run", action="store_true", help="Queue only, print planned exec without running")

    return p


# ---------------- Internal helpers ----------------

def _read_results() -> list[dict]:
    try:
        if not RESULTS_PATH.exists():
            return []
        data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        return list(data.get("results") or [])
    except Exception:
        return []


def _append_command(cmd: str, note: str | None = None, id_hint: str | None = None) -> dict:
    try:
        data = json.loads(COMMANDS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {"version": 1, "commands": []}
    except Exception:
        data = {"version": 1, "commands": []}

    item_id = id_hint or f"cmd_{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
    item = {
        "id": item_id,
        "cmd": cmd,
        "cwd": None,
    }
    if note:
        item["note"] = note

    data["commands"] = (data.get("commands") or []) + [item]
    COMMANDS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return item


def _run_runner_and_record(dry_run: bool) -> int:
    if dry_run:
        print(f"[RovoDev] (dry-run) Would execute runner: python {RUNNER_PATH}")
        return 0

    py = sys.executable or "python"
    proc = subprocess.run([py, str(RUNNER_PATH)], capture_output=True, text=True, encoding="utf-8")
    if proc.stdout:
        print(proc.stdout)
    if proc.returncode != 0 and proc.stderr:
        print(proc.stderr, file=sys.stderr)

    results = _read_results()
    print(f"[RovoDev] Results total: {len(results)}")
    if results:
        last = results[-1]
        print(f"[RovoDev] Last: id={last.get('id')} rc={last.get('returncode')}")
        if MEMORY_AVAILABLE:
            try:
                main_progress_update(
                    "Executed queued commands via one-shot runner",
                    [
                        f"total_results={len(results)}",
                        f"last_id={last.get('id')} rc={last.get('returncode')}",
                    ],
                )
            except Exception:
                pass

    return proc.returncode


# ---------------- Commands ----------------

def cmd_rovodev_run(args: argparse.Namespace) -> int:
    # 1) Ensure project dir
    ensure_project_dir()

    # 2) Optional source indexing and config persistence
    source_path = Path(args.source) if args.source else None
    if source_path is not None:
        if source_path.exists():
            build_source_index(source_path)
        # Save even if not exists to keep trace
        save_acli_config(source_path)
    else:
        save_acli_config(None)

    # 3) Queue a sandbox runner test
    item = queue_runner_test()

    # 4) Record progress memory (project-scoped)
    if MEMORY_AVAILABLE:
        summary = "Queued sandbox test command via safe runner"
        details = [
            f"command_id={item.get('id')}",
            "file=tmp_rovodev_commands.json",
        ]
        try:
            main_progress_update(summary, details)
        except Exception:
            pass

    # human-friendly output
    print("[RovoDev] Project prepared: copilot-debug")
    if source_path:
        print(f"[RovoDev] Source set: {source_path}")
    print(f"[RovoDev] Queued: {item}")
    print("[RovoDev] Execute queue with: python tools/runner/tmp_rovodev_single_run.py")
    return 0


def cmd_rovodev_exec(args: argparse.Namespace) -> int:
    return _run_runner_and_record(dry_run=args.dry_run)


def _crash_cmd_for_mode(mode: str) -> tuple[str, str, str]:
    if mode == "timeout":
        return (
            "node tools/run-python-safe.mjs -c \"import time; time.sleep(999)\"",
            "simulate timeout",
            "crash_auto_timeout",
        )
    if mode == "stderr":
        return (
            "node tools/run-python-safe.mjs -c \"import sys; sys.stderr.write('ERR!\\n')\"",
            "simulate stderr output",
            "crash_auto_stderr",
        )
    # nonzero
    return (
        "node tools/run-python-safe.mjs -c \"import sys; sys.exit(3)\"",
        "simulate nonzero exit",
        "crash_auto_nonzero",
    )


def cmd_rovodev_crash_test(args: argparse.Namespace) -> int:
    cmd, note, _ = _crash_cmd_for_mode(args.mode)
    item = _append_command(cmd, note)

    if MEMORY_AVAILABLE:
        try:
            main_progress_update(
                "Queued project-scoped crash-test command",
                [f"mode={args.mode}", f"id={item['id']}", "safe_runner=enabled"],
            )
        except Exception:
            pass

    print(f"[RovoDev] Queued crash-test: {item}")
    print("[RovoDev] Execute queue with: Acli rovodev exec (or rd rovodev exec)")
    return 0


def cmd_rovodev_crash_auto(args: argparse.Namespace) -> int:
    modes = [args.mode] if args.mode != "all" else ["timeout", "stderr", "nonzero"]
    queued_ids: list[str] = []

    # Prepend a sanity test to check Python path is ok
    sanity_id = "crash_auto_sanity"
    _append_command(
        "node tools/run-python-safe.mjs -c \"print('PY_OK')\"",
        note="sanity check",
        id_hint=sanity_id,
    )
    queued_ids.append(sanity_id)

    for m in modes:
        cmd, note, id_hint = _crash_cmd_for_mode(m)
        item = _append_command(cmd, note, id_hint=id_hint)
        queued_ids.append(item["id"])

    if MEMORY_AVAILABLE:
        try:
            main_progress_update(
                "Queued crash-tests (auto)",
                [f"modes={','.join(modes)}", f"queued={len(queued_ids)}"] + [f"id={i}" for i in queued_ids],
            )
        except Exception:
            pass

    # Execute immediately
    rc = _run_runner_and_record(dry_run=args.dry_run)

    # Summarize and record
    if not args.dry_run:
        try:
            py = sys.executable or "python"
            summ = ROOT / "copilot_debug" / "memory" / "summarize_results.py"
            subprocess.run([py, str(summ), *queued_ids], check=False)
        except Exception:
            pass

    return rc


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    ns = parser.parse_args(argv)

    if ns.command == "rovodev" and ns.subcommand == "run":
        return cmd_rovodev_run(ns)
    if ns.command == "rovodev" and ns.subcommand == "exec":
        return cmd_rovodev_exec(ns)
    if ns.command == "rovodev" and ns.subcommand == "crash-test":
        return cmd_rovodev_crash_test(ns)
    if ns.command == "rovodev" and ns.subcommand == "crash-auto":
        return cmd_rovodev_crash_auto(ns)

    parser.print_help()
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
