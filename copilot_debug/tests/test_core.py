import json
import os
import shutil
import tempfile
import time
from datetime import datetime
from pathlib import Path
import unittest

from copilot_debug import core


class TestCopilotDebugCore(unittest.TestCase):
    def setUp(self):
        # Workspace root = 2 levels up from this test file
        self.workspace_root = Path(__file__).resolve().parents[2]
        self.tmp_root = self.workspace_root / (
            "tmp_rovodev_tests_" + datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        )
        self.tmp_root.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        if self.tmp_root.exists():
            shutil.rmtree(self.tmp_root, ignore_errors=True)

    def test_ensure_project_dir_creates_directory_and_gitkeep(self):
        base = self.tmp_root / "proj"
        self.assertFalse(base.exists())
        p = core.ensure_project_dir(base)
        self.assertTrue(p.exists())
        self.assertTrue((p / ".gitkeep").exists())

    def test_save_acli_config_with_none_and_with_path(self):
        base = self.tmp_root / "proj"
        # None source
        path1 = core.save_acli_config(None, base=base)
        data1 = json.loads(path1.read_text(encoding="utf-8"))
        self.assertIsNone(data1["source"])
        self.assertIn("updated_at", data1)

        # With source path
        src = self.tmp_root / "src"
        src.mkdir()
        path2 = core.save_acli_config(src, base=base)
        data2 = json.loads(path2.read_text(encoding="utf-8"))
        self.assertEqual(Path(data2["source"]).resolve(), src.resolve())

    def test_build_source_index_nonexistent(self):
        base = self.tmp_root / "proj"
        src = self.tmp_root / "nonexistent_src"
        index_path = core.build_source_index(src, depth=2, limit=5, base=base)
        self.assertTrue(index_path.exists())
        payload = json.loads(index_path.read_text(encoding="utf-8"))
        self.assertIn("warning", payload)
        self.assertEqual(payload.get("items"), [])

    def test_build_source_index_with_tree(self):
        base = self.tmp_root / "proj"
        src = self.tmp_root / "src"
        (src / "d1").mkdir(parents=True)
        (src / "d2").mkdir(parents=True)
        (src / "d1" / "f1.txt").write_text("x", encoding="utf-8")
        (src / "f_root.txt").write_text("y", encoding="utf-8")

        index_path = core.build_source_index(src, depth=2, limit=10, base=base)
        payload = json.loads(index_path.read_text(encoding="utf-8"))

        # top-level items should include d1, d2, f_root.txt
        names = {it["name"] for it in payload["items"]}
        self.assertTrue({"d1", "d2", "f_root.txt"}.issubset(names))

        # d1 should have children limited by depth
        d1 = next(it for it in payload["items"] if it["name"] == "d1")
        self.assertIn("children", d1)
        child_names = {c["name"] for c in d1["children"]}
        self.assertIn("f1.txt", child_names)

    def test_queue_runner_test_creates_and_appends(self):
        # Use custom base for queue files
        base = self.tmp_root
        cmd1 = core.queue_runner_test(base=base)
        self.assertIn("id", cmd1)
        # Safe runner will invoke Python via Node
        self.assertTrue(cmd1["cmd"].startswith("node tools/run-python-safe.mjs"))

        # Read back commands JSON
        cmds_path = base / "tmp_rovodev_commands.json"
        data = json.loads(cmds_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data.get("commands", [])), 1)

        # Append again and ensure growth
        cmd2 = core.queue_runner_test(base=base)
        data2 = json.loads(cmds_path.read_text(encoding="utf-8"))
        self.assertGreater(len(data2.get("commands", [])), len(data.get("commands", [])))

        # Ensure results file exists as well
        res_path = base / "tmp_rovodev_results.json"
        self.assertTrue(res_path.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
