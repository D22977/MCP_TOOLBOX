RovoDev CLI usage

Prerequisites:
- Python available in PATH (for the runner and CLI)

Commands:
- rd help
  Shows help.

- rd rovodev run [--source <path-to-acLISANBOX>]
  Thin PowerShell wrapper that forwards to Python module `copilot_debug.cli`.
  Ensures project folder copilot-debug exists, optionally indexes the source path, saves `.acli_config.json`, and queues a sandbox command in `tmp_rovodev_commands.json`.

To execute queued commands, run one of:
- python tools/runner/tmp_rovodev_single_run.py
- python tools/runner/tmp_rovodev_py_runner.py (keeps watching the queue)

TDD / Tests:
- Run all tests:
  python -m unittest discover -s copilot_debug/tests -p "test_*.py" -v

Notes:
- The runner writes outputs to tmp_rovodev_results.json
- You can edit tmp_rovodev_commands.json manually if needed
