#!/usr/bin/env python3
"""
Read the content of a newly added text file named "新增 文字文件.txt".

Features
- Searches the entire workspace for a file with the exact name if a path is not provided.
- Tries multiple encodings safe for Chinese text (UTF-8, Big5/CP950, GB18030, etc.).
- Forces stdout/stderr to UTF-8 to avoid mojibake on Windows consoles.
- Prints the content to stdout and reports the encoding used.

Usage
- python excel_report_converter/tools/misc/read_added_text_file.py
- python excel_report_converter/tools/misc/read_added_text_file.py <path-to-file>
"""

from __future__ import annotations

import io
import os
import sys
from typing import Optional, Tuple

DEFAULT_FILENAME = "新增 文字文件.txt"


def force_text_stream_utf8(stream):
    """Force a text stream (stdout/stderr) to UTF-8 if possible.

    On Python 3.7+, TextIOBase has reconfigure(). If not available, wrap the
    underlying buffer with a UTF-8 TextIOWrapper. Falls back silently if both
    strategies fail.
    """
    try:
        # Python 3.7+: best option, preserves stream semantics
        stream.reconfigure(encoding="utf-8")
        return stream
    except Exception:
        pass
    try:
        buffer = getattr(stream, "buffer", None)
        if buffer is not None:
            return io.TextIOWrapper(buffer, encoding="utf-8", errors="strict", newline="\n")
    except Exception:
        pass
    return stream


def find_file(filename: str = DEFAULT_FILENAME, start_dir: str = ".") -> Optional[str]:
    """Search recursively for a file name starting from start_dir.

    Returns the first matching path or None if not found.
    """
    for root, _dirs, files in os.walk(start_dir):
        # exact name match
        if filename in files:
            return os.path.join(root, filename)
    return None


def try_read_with_encodings(path: str) -> Tuple[str, str]:
    """Attempt to read a text file using a list of common encodings.

    Returns (content, encoding) on success.
    Raises the last exception if none of the encodings work.
    """
    encodings = [
        "utf-8",
        "utf-8-sig",
        "cp950",   # Big5 (Traditional Chinese, Taiwan)
        "big5",
        "gb18030", # Simplified Chinese superset
        "cp936",   # GBK / Simplified Chinese (Windows)
    ]
    last_err: Optional[Exception] = None
    for enc in encodings:
        try:
            with open(path, "r", encoding=enc) as f:
                text = f.read()
            return text, enc
        except Exception as e:  # noqa: BLE001 - intentional broad catch to try fallbacks
            last_err = e
            continue
    # If all fail, re-raise the last error
    assert last_err is not None
    raise last_err


def read_new_text_file(path: Optional[str] = None) -> Tuple[str, str, str]:
    """Read the target text file and return a tuple (resolved_path, encoding, content).

    If path is None, the function searches from the workspace root (".") for
    a file named DEFAULT_FILENAME.
    """
    resolved_path = path
    if resolved_path is None:
        resolved_path = find_file(DEFAULT_FILENAME, ".")
        if resolved_path is None:
            raise FileNotFoundError(
                f"File '{DEFAULT_FILENAME}' not found anywhere under the current directory.")

    if not os.path.exists(resolved_path):
        raise FileNotFoundError(f"File not found: {resolved_path}")

    content, encoding = try_read_with_encodings(resolved_path)
    return resolved_path, encoding, content


def main(argv: list[str]) -> int:
    # Force stdout/stderr to UTF-8 for correct Chinese output on Windows
    sys.stdout = force_text_stream_utf8(sys.stdout)
    sys.stderr = force_text_stream_utf8(sys.stderr)

    # Accept optional path argument
    user_path = argv[1] if len(argv) > 1 else None
    try:
        resolved_path, encoding, content = read_new_text_file(user_path)
    except FileNotFoundError as e:
        print(f"❌ {e}")
        return 1
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to read file: {e}")
        return 2

    print(f"✅ Read file: {resolved_path}")
    print(f"🔤 Encoding: {encoding}")
    print("—— Content Start ——")
    # Print without adding extra newlines
    sys.stdout.write(content)
    if not content.endswith("\n"):
        print()
    print("—— Content End ——")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
