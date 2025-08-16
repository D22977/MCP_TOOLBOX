#!/usr/bin/env python3
"""
MCP Server Launcher
- Reads MCP_Toolbox/config/mcp_config.json
- Starts configured MCP servers (e.g., run-python sandbox via Deno)
- Designed to be used standalone while the multi-agent project is not yet integrated

Usage examples:
  python -m MCP_Toolbox.core.mcp_server_launcher --start run-python
  python -m MCP_Toolbox.core.mcp_server_launcher --start-all
  python MCP_Toolbox/core/mcp_server_launcher.py --start run-python --no-warmup

This does not require PowerShell and avoids executing local .py code for sandboxed execution.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional

CONFIG_PATH = Path(__file__).resolve().parents[1] / 'config' / 'mcp_config.json'


def load_mcp_config(path: Path = CONFIG_PATH) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f'MCP config not found: {path}')
    with path.open('r', encoding='utf-8') as f:
        return json.load(f)


def _merge_env(extra: Optional[Dict[str, str]]) -> Dict[str, str]:
    env = os.environ.copy()
    if extra:
        env.update({k: str(v) for k, v in extra.items()})
    return env


def _deno_available() -> bool:
    return shutil.which('deno') is not None


def _build_cmd(command: str, args: List[str]) -> List[str]:
    return [command, *args]


def start_run_python(spec: Dict[str, Any], warmup: bool = True, dry_run: bool = False) -> subprocess.Popen | None:
    """Special handling for @pydantic/mcp-run-python to run warmup then stdio."""
    command: str = spec.get('command', 'deno')
    args: List[str] = list(spec.get('args', []))
    env: Dict[str, str] = _merge_env(spec.get('env'))

    if command != 'deno':
        # Fallback to generic start
        return start_generic(spec, dry_run=dry_run)

    if not _deno_available():
        print('❌ Deno is not available on PATH. Please install from https://deno.com')
        return None

    # Determine base args and mode
    mode = None
    base_args = args[:]
    if base_args and base_args[-1] in {'stdio', 'sse', 'streamable_http', 'warmup'}:
        mode = base_args[-1]
        base_args = base_args[:-1]

    # Warmup first to cache stdlib and wheels (best effort)
    if warmup:
        warmup_args = base_args + ['warmup']
        warmup_cmd = _build_cmd(command, warmup_args)
        print('🔥 WARMUP:', ' '.join(warmup_cmd))
        if not dry_run:
            try:
                subprocess.run(warmup_cmd, env=env, check=False)
            except Exception as e:
                print(f'⚠️ Warmup failed (continuing): {e}')

    # Start stdio server
    stdio_args = base_args + ['stdio']
    stdio_cmd = _build_cmd(command, stdio_args)
    print('🔌 START:', ' '.join(stdio_cmd))
    if dry_run:
        return None
    try:
        proc = subprocess.Popen(stdio_cmd, env=env)
        print(f'✅ run-python started (PID {proc.pid})')
        return proc
    except Exception as e:
        print(f'❌ Failed to start run-python: {e}')
        return None


def start_generic(spec: Dict[str, Any], dry_run: bool = False) -> subprocess.Popen | None:
    command: str = spec.get('command')
    args: List[str] = list(spec.get('args', []))
    env: Dict[str, str] = _merge_env(spec.get('env'))
    if not command:
        print('❌ Missing command in server spec')
        return None

    cmd = _build_cmd(command, args)
    print('🔌 START:', ' '.join(cmd))
    if dry_run:
        return None
    try:
        proc = subprocess.Popen(cmd, env=env)
        print(f'✅ Server started (PID {proc.pid})')
        return proc
    except Exception as e:
        print(f'❌ Failed to start server: {e}')
        return None


def start_servers(config: Dict[str, Any], targets: Optional[List[str]] = None, warmup: bool = True, dry_run: bool = False) -> Dict[str, Any]:
    servers = config.get('mcpServers', {})
    procs: Dict[str, subprocess.Popen | None] = {}

    def should_start(name: str, spec: Dict[str, Any]) -> bool:
        if spec.get('disabled', False):
            return False
        if targets is None:
            return True
        return name in targets

    for name, spec in servers.items():
        if not should_start(name, spec):
            continue
        print(f'==> Launching MCP server: {name}')
        if name == 'run-python':
            procs[name] = start_run_python(spec, warmup=warmup, dry_run=dry_run)
        else:
            procs[name] = start_generic(spec, dry_run=dry_run)

    return {
        'started': [k for k, v in procs.items() if v is not None],
        'failed': [k for k, v in procs.items() if v is None],
    }


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description='MCP Toolbox Server Launcher')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--start-all', action='store_true', help='Start all enabled servers')
    g.add_argument('--start', nargs='+', help='Start specific server(s) by name, e.g., run-python')
    p.add_argument('--no-warmup', action='store_true', help='Skip warmup step for run-python')
    p.add_argument('--dry-run', action='store_true', help='Print commands without executing')
    args = p.parse_args(argv)

    try:
        cfg = load_mcp_config()
    except Exception as e:
        print(f'❌ {e}')
        return 1

    targets = None if args.start_all else args.start
    res = start_servers(cfg, targets=targets, warmup=not args.no_warmup, dry_run=args.dry_run)

    if res['failed']:
        print(f"⚠️ Some servers failed: {', '.join(res['failed'])}")
        # Non-zero exit if any failed in non-dry-run
        return 0 if args.dry_run else (1 if len(res['failed']) == len(targets or []) else 0)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
