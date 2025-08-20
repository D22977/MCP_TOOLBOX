import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import unittest

from copilot_debug import cli


class TestCli(unittest.TestCase):
    def setUp(self):
        # Workspace root = 2 levels up from this test file
        self.workspace_root = Path(__file__).resolve().parents[2]
        self.tmp_root = self.workspace_root / (
            "tmp_rovodev_tests_cli_" + datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
        )
        self.tmp_root.mkdir(parents=True, exist_ok=True)

    def tearDown(self):
        if self.tmp_root.exists():
            shutil.rmtree(self.tmp_root, ignore_errors=True)

    def test_parser(self):
        p = cli.build_parser()
        ns = p.parse_args(["rovodev", "run", "--source", str(self.tmp_root)])
        self.assertEqual(ns.command, "rovodev")
        self.assertEqual(ns.subcommand, "run")
        self.assertEqual(ns.source, str(self.tmp_root))

        ns2 = p.parse_args(["rovodev", "exec", "--dry-run"])  # new exec
        self.assertEqual(ns2.command, "rovodev")
        self.assertEqual(ns2.subcommand, "exec")
        self.assertTrue(ns2.dry_run)

    def test_run_then_exec_flow(self):
        # run
        rc1 = cli.main(["rovodev", "run", "--source", str(self.tmp_root)])
        self.assertEqual(rc1, 0)

        # ensure command queued
        cmd_path = self.workspace_root / "tmp_rovodev_commands.json"
        data = json.loads(cmd_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(data.get("commands", [])), 1)

        # exec in dry-run mode to avoid actually running external processes here
        rc2 = cli.main(["rovodev", "exec", "--dry-run"])
        self.assertEqual(rc2, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
