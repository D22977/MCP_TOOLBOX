#!/usr/bin/env python3
from __future__ import annotations
import argparse
from copilot_debug.memory.update_project_memory import main_progress_update


def main():
    p = argparse.ArgumentParser(description="Write project-scoped progress memory entry")
    p.add_argument("--summary", required=True, help="Summary line for the progress entry")
    p.add_argument("--detail", action="append", default=[], help="Detail lines (repeatable)")
    args = p.parse_args()

    main_progress_update(args.summary, args.detail or [])


if __name__ == "__main__":
    main()
