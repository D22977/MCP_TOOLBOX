from __future__ import annotations
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[1]
COMMANDS_PATH = ROOT / "tmp_rovodev_commands.json"
RESULTS_PATH = ROOT / "tmp_rovodev_results.json"
PROJECT_DIR = ROOT / "copilot-debug"


@dataclass
class SourceEntry:
    name: str
    fullName: str
    type: str  # 'dir' | 'file'
    size: Optional[int]
    lastWriteTime: str
    children: Optional[List[Dict[str, Any]]] = None


def ensure_project_dir(base: Path = PROJECT_DIR) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    keep = base / ".gitkeep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")
    return base


def save_acli_config(source: Optional[Path], base: Path = PROJECT_DIR) -> Path:
    base = ensure_project_dir(base)
    cfg = {
        "source": str(source) if source else None,
        "updated_at": datetime.utcnow().isoformat() + "Z",
    }
    path = base / ".acli_config.json"
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


def _iter_children(path: Path, limit: int | None = 100) -> Iterable[Path]:
    try:
        count = 0
        for p in sorted(path.iterdir()):
            yield p
            count += 1
            if limit is not None and count >= limit:
                break
    except Exception:
        return


def build_source_index(source: Path, depth: int = 2, limit: int = 100, base: Path = PROJECT_DIR) -> Path:
    base = ensure_project_dir(base)
    index_path = base / "acLISANBOX_index.json"

    def make_entry(p: Path, current_depth: int) -> Dict[str, Any]:
        entry: Dict[str, Any] = {
            "name": p.name,
            "fullName": str(p),
            "type": "dir" if p.is_dir() else "file",
            "size": None if p.is_dir() else (p.stat().st_size if p.exists() else None),
            "lastWriteTime": datetime.utcfromtimestamp(p.stat().st_mtime).isoformat() + "Z" if p.exists() else None,
        }
        if p.is_dir() and current_depth < depth:
            children = []
            for c in _iter_children(p, limit=limit):
                children.append(make_entry(c, current_depth + 1))
            entry["children"] = children
        return entry

    payload = {
        "source": str(source),
        "indexedAt": datetime.utcnow().isoformat() + "Z",
        "maxChildrenPerDir": limit,
        "maxDepth": depth,
        "items": [],
    }

    if source.exists():
        items: List[Dict[str, Any]] = []
        for p in _iter_children(source, limit=limit):
            items.append(make_entry(p, current_depth=1))
        payload["items"] = items
    else:
        payload["warning"] = "Source path does not exist"

    tmp = index_path.with_suffix(index_path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(index_path)
    return index_path


def _read_json(path: Path, default: Dict[str, Any]) -> Dict[str, Any]:
    try:
        if not path.exists():
            return default
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _write_json(path: Path, obj: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def queue_runner_test(base: Path = ROOT) -> Dict[str, Any]:
    commands_path = base / "tmp_rovodev_commands.json"
    results_path = base / "tmp_rovodev_results.json"

    cmds = _read_json(commands_path, {"version": 1, "commands": []})
    lst = list(cmds.get("commands") or [])
    cmd_id = "rovodev_run_" + datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    # Use Node safe runner to execute the Python sandbox script
    item = {
        "id": cmd_id,
        "cmd": "node tools/run-python-safe.mjs tmp_rovodev_sandbox_test.py",
        "cwd": None,
    }
    lst.append(item)
    _write_json(commands_path, {"version": 1, "commands": lst})
    # Ensure results file exists
    _write_json(
        results_path,
        {"version": 1, "results": _read_json(results_path, {"version": 1, "results": []}).get("results", [])},
    )
    return item
