#!/usr/bin/env python3
"""
MCP-based memory loader (host-assisted), "lazy mode".
- Reads important memory files from the host filesystem
- Generates Python code and executes it in the MCP run-python sandbox (Deno + Pyodide)
- Prints a consolidated handover summary with key sections

Host requirements: python + `mcp` package, and `deno` on PATH.

Usage:
  python MCP_Toolbox/tools/mcp_load_memory.py

Notes:
- No host project scripts are executed; only file contents are read and summarized in the sandbox.
- To add more files, extend `CANDIDATE_PATHS`.
"""
from __future__ import annotations

import asyncio
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

ROOT = Path(__file__).resolve().parents[2]  # repo root

CANDIDATE_PATHS = [
    # handover core
    'excel_report_converter/handover/AI_TAKEOVER_REPORT.json',
    'excel_report_converter/handover/HANDOVER_STATUS.json',
    'excel_report_converter/handover/HANDOVER_STATUS_UPDATED.json',
    'excel_report_converter/handover/NEXT_STEPS.md',
    'excel_report_converter/handover/RECENT_UPDATES_SUMMARY.json',
    'excel_report_converter/handover/HANDOVER_MEMORY.md',
    # toolbox & memory
    'MCP_Toolbox/data/local_memory.json',
    'MCP_Toolbox/config/memory_constitution.json',
]


@dataclass
class HostFile:
    path: Path
    rel: str
    content: str
    mtime: float
    size: int


def collect_host_files() -> List[HostFile]:
    files: List[HostFile] = []
    for rel in CANDIDATE_PATHS:
        p = ROOT / rel
        if not p.exists() or not p.is_file():
            continue
        try:
            text = p.read_text(encoding='utf-8')
        except Exception:
            try:
                text = p.read_text(errors='ignore')
            except Exception:
                continue
        stat = p.stat()
        files.append(HostFile(path=p, rel=rel, content=text, mtime=stat.st_mtime, size=stat.st_size))
    return files


def build_python_code(files: List[HostFile]) -> str:
    """Build a Python program (to be executed in the sandbox) that:
    - Parses known JSON/MD files
    - Prints structured sections: status, files, next steps, recent updates, constitution highlights
    """
    payload = {
        'files': [
            {
                'rel': f.rel,
                'mtime': f.mtime,
                'size': f.size,
                'content': f.content,
            }
            for f in files
        ]
    }
    payload_json = json.dumps(payload, ensure_ascii=False)

    code = f"""
# -*- coding: utf-8 -*-
import json, textwrap, re

data = json.loads({payload_json!r})

# helpers

def safe_json_loads(s):
    try:
        return json.loads(s)
    except Exception:
        return None

def md_summary(md: str, lines: int = 8) -> str:
    parts = [line.rstrip() for line in md.splitlines() if line.strip()]
    return "\n".join(parts[:lines])

# classify files
by_rel = {f['rel']: f for f in data['files']}

status = {}
if 'excel_report_converter/handover/HANDOVER_STATUS_UPDATED.json' in by_rel:
    status = safe_json_loads(by_rel['excel_report_converter/handover/HANDOVER_STATUS_UPDATED.json']['content']) or {{}}
elif 'excel_report_converter/handover/HANDOVER_STATUS.json' in by_rel:
    status = safe_json_loads(by_rel['excel_report_converter/handover/HANDOVER_STATUS.json']['content']) or {{}}

recent = None
if 'excel_report_converter/handover/RECENT_UPDATES_SUMMARY.json' in by_rel:
    recent = safe_json_loads(by_rel['excel_report_converter/handover/RECENT_UPDATES_SUMMARY.json']['content'])

constitution = None
if 'MCP_Toolbox/config/memory_constitution.json' in by_rel:
    constitution = safe_json_loads(by_rel['MCP_Toolbox/config/memory_constitution.json']['content'])

next_steps_md = ''
if 'excel_report_converter/handover/NEXT_STEPS.md' in by_rel:
    next_steps_md = by_rel['excel_report_converter/handover/NEXT_STEPS.md']['content']

handover_md = ''
if 'excel_report_converter/handover/HANDOVER_MEMORY.md' in by_rel:
    handover_md = by_rel['excel_report_converter/handover/HANDOVER_MEMORY.md']['content']

# output
print('<status>success</status>')
print(f"<file_count>{{len(data['files'])}}</file_count>")

print('\n=== Files Loaded ===')
for i, f in enumerate(data['files'], 1):
    name = f["rel"]
    size = f["size"]
    print(f"  {{i}}. {{name}} ({{size}} bytes)")

print('\n=== Handover Status ===')
if status:
    # try to show key fields commonly present
    for k in ['handover_version', 'last_updated', 'system_ready', 'next_action']:
        if k in status:
            print(f"{k}: {status[k]}")
    # fallback: show top-level keys
    if not any(k in status for k in ['handover_version','last_updated','system_ready','next_action']):
        print('keys:', ', '.join(list(status.keys())[:10]))
else:
    print('(no status found)')

print('\n=== Next Steps (from NEXT_STEPS.md) ===')
if next_steps_md:
    print(md_summary(next_steps_md, lines=12))
else:
    print('(no NEXT_STEPS.md found)')

print('\n=== Recent Updates ===')
if isinstance(recent, dict):
    # show first few items/keys
    keys = list(recent.keys())
    if keys:
        print('items:', ', '.join(keys[:8]))
    # pretty-print small fields if present
    for key in ['highlights', 'summary', 'notes']:
        if key in recent:
            val = recent[key]
            text = json.dumps(val, ensure_ascii=False, indent=2) if not isinstance(val, str) else val
            head = (text[:600] + '...') if len(text) > 600 else text
            print(f"-- {key} --\n" + textwrap.indent(head, '  '))
else:
    print('(no recent updates found)')

print('\n=== Constitution Highlights ===')
if isinstance(constitution, dict):
    # show rules or headings if available
    keys = list(constitution.keys())
    print('sections:', ', '.join(keys[:10]))
else:
    print('(no constitution found)')

print('\n=== Handover Notes (from HANDOVER_MEMORY.md) ===')
if handover_md:
    print(md_summary(handover_md, lines=12))
else:
    print('(no HANDOVER_MEMORY.md found)')

# final snippet previews for debugging
print('\n<snippets>')
for f in data['files']:
    rel = f['rel']
    content = f['content']
    head = (content[:300] + '...') if len(content) > 300 else content
    print(f"--- {{rel}} ---\n" + textwrap.indent(head, '    '))
print('</snippets>')
"""
    return code


async def run_in_sandbox(code: str) -> str:
    deno_cmd = os.environ.get('ROVODEV_DENO', 'deno')
    args = [
        'run',
        '-N',
        '-R=node_modules',
        '-W=node_modules',
        '--node-modules-dir=auto',
        'jsr:@pydantic/mcp-run-python',
        'stdio',
    ]
    server_params = StdioServerParameters(command=deno_cmd, args=args)
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool('run_python_code', {'python_code': code})
            if not result.content:
                return ''
            c = result.content[0]
            try:
                return c.text  # type: ignore[attr-defined]
            except Exception:
                return str(c)


def main() -> int:
    files = collect_host_files()
    code = build_python_code(files)
    out = asyncio.run(run_in_sandbox(code))
    print(out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
