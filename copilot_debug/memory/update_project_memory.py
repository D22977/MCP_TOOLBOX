#!/usr/bin/env python3
"""
使用 MCP 記憶系統為本專案建立/更新記憶與進度紀錄。
若 MCP 記憶系統不可用，會寫入本地備份檔案。
(專案級隔離) 使用專案內的 mcp_memory.db，避免與其他專案混用。
"""

from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path

# 盡量使用 MCP 記憶系統，如不可用則降級為本地檔案
try:
    from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem
    MCP_AVAILABLE = True
except Exception:
    MCP_AVAILABLE = False

ROOT = Path(__file__).resolve().parents[2]
PROJECT_MEM_DIR = ROOT / "copilot-debug" / "memory"
PROJECT_MEM_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_MEM_FILE = PROJECT_MEM_DIR / "project_memory_backup.json"
PROGRESS_LOG = PROJECT_MEM_DIR / "progress_log.md"
PROJECT_DB = PROJECT_MEM_DIR / "mcp_memory.db"  # 專案級 DB


def _now_iso() -> str:
    return datetime.utcnow().isoformat() + "Z"


def add_memory_entry(content: str, metadata: dict) -> dict:
    """新增一筆記憶內容到 MCP 記憶系統，或寫入本地備份。"""
    # 以固定 category/key 管理本專案記憶；key 使用遞增時間戳避免覆蓋
    category = "copilot_debug_project"
    key = f"entry_{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"

    if MCP_AVAILABLE:
        try:
            mem = MCPMemorySystem(db_path=str(PROJECT_DB))
            ok = mem.store_memory(category=category, key=key, value={
                "content": content,
                "timestamp": _now_iso()
            }, metadata=metadata, importance=metadata.get("importance", 5))
            if ok:
                return {"status": "ok", "backend": "mcp", "category": category, "key": key}
        except Exception:
            # 降級到本地
            pass

    # Local fallback
    backup = []
    if LOCAL_MEM_FILE.exists():
        try:
            backup = json.loads(LOCAL_MEM_FILE.read_text(encoding="utf-8"))
        except Exception:
            backup = []
    backup.append({
        "category": category,
        "key": key,
        "value": {"content": content, "timestamp": _now_iso()},
        "metadata": metadata
    })
    LOCAL_MEM_FILE.write_text(json.dumps(backup, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"status": "ok", "backend": "local", "category": category, "key": key}


def append_progress_log(lines: list[str]) -> None:
    PROGRESS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with PROGRESS_LOG.open("a", encoding="utf-8") as f:
        for line in lines:
            f.write(line.rstrip("\n") + "\n")


def main_initial_bootstrap():
    content = (
        "ACLI/Rovodev 安全執行器與 TDD 基礎已建立：\n"
        "- 建立 tools/run-python-safe.mjs（timeout/kill-tree/JSON trace）\n"
        "- Acli/rd 薄包裝 -> python -m copilot_debug.cli\n"
        "- TDD 測試：copilot_debug/tests/*\n"
        "- queue_runner_test 使用安全執行器\n"
    )
    meta = {
        "type": "bootstrap",
        "component": "copilot_debug",
        "importance": 7,
        "tags": ["acli", "rovodev", "safe_runner", "tdd"],
        "project_scoped": True,
    }
    result = add_memory_entry(content, meta)

    append_progress_log([
        f"### {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%SZ')} - 🧠 初始化專案記憶",
        "- 已建立安全執行器與 TDD 基礎",
        f"- 記憶寫入：{result['backend']} ({result['category']}/{result['key']})",
        ""
    ])

    print("✅ 專案記憶初始化完成", result)


def main_progress_update(summary: str, details: list[str] | None = None):
    content = summary + ("\n" + "\n".join(details) if details else "")
    meta = {
        "type": "progress_update",
        "component": "copilot_debug",
        "importance": 5,
        "tags": ["progress", "tdd", "safe_runner"],
        "project_scoped": True,
    }
    result = add_memory_entry(content, meta)
    append_progress_log([
        f"### {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%SZ')} - 📈 進度更新",
        f"- {summary}",
        *[f"  - {d}" for d in (details or [])],
        f"- 記憶寫入：{result['backend']} ({result['category']}/{result['key']})",
        ""
    ])
    print("✅ 進度記錄完成", result)


if __name__ == "__main__":
    # 預設執行初始化（可後續擴充 argparse 接參數類型）
    main_initial_bootstrap()
