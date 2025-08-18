#!/usr/bin/env python3
"""
創建 .qwen 目錄和基本配置文件
"""

import os
from pathlib import Path
import json

def main():
    # 創建 .qwen 目錄
    qwen_dir = Path(__file__).parent / ".qwen"
    qwen_dir.mkdir(exist_ok=True)
    
    print(f"[DIR] 創建目錄: {qwen_dir}")
    
    # 創建基本的 settings.json 配置文件
    settings = {
        "cli": {
            "debug": True,
            "logLevel": "info"
        },
        "plugins": [
            {
                "name": "bmad-mcp-plugin",
                "path": "./bmad-mcp-plugin",
                "enabled": True
            }
        ],
        "agents": [
            {
                "id": "bmad-api-service",
                "name": "BMAD API Service",
                "description": "A RESTful API wrapper for the BMAD-METHOD framework",
                "path": "./bmad-api-service",
                "entrypoint": "server.js",
                "runtime": "nodejs",
                "port": 3000,
                "status_endpoint": "/status",
                "enabled": True
            }
        ]
    }
    
    settings_file = qwen_dir / "settings.json"
    with open(settings_file, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
    
    print(f"[FILE] 創建配置文件: {settings_file}")
    
    # 創建空的 log 文件
    log_file = qwen_dir / "qwen.log"
    log_file.touch()
    print(f"[FILE] 創建日誌文件: {log_file}")
    
    print("\n[SUCCESS] .qwen 目錄和基本配置文件創建完成!")
    print("現在可以嘗試使用 qwen CLI 的 debug 模式:")
    print("  qwen --debug")
    
    return 0

if __name__ == "__main__":
    exit(main())