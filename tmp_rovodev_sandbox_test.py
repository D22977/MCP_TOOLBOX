#!/usr/bin/env python3
import os, sys, platform, json

print("PY_SANDBOX_OK")
print("python_version=", platform.python_version())
print("executable=", sys.executable)
print("cwd=", os.getcwd())
print("sample_calc=", sum(range(1, 6)))

# Emit structured output too
print(json.dumps({
    "ok": True,
    "engine": "MCP Toolbox runner bridge",
    "python_version": platform.python_version(),
    "cwd": os.getcwd(),
    "calc_sum_1_to_5": sum(range(1, 6)),
}, ensure_ascii=False))
