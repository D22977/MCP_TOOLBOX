#!/usr/bin/env python3
"""
BMAD API Service 啟動腳本
用於手動啟動 BMAD API Service 以進行測試
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    # 定義服務路徑
    service_path = Path(__file__).parent / "bmad-api-service"
    
    # 檢查服務目錄是否存在
    if not service_path.exists():
        print(f"[ERROR] 找不到 BMAD API Service 目錄: {service_path}")
        return 1
    
    # 構造啟動命令
    cmd = ["node", "server.js"]
    
    print(f"[START] 啟動 BMAD API Service...")
    print(f"[PATH] 服務路徑: {service_path}")
    print(f"[CMD] 執行命令: {' '.join(cmd)}")
    
    try:
        # 啟動服務
        process = subprocess.Popen(
            cmd,
            cwd=str(service_path),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # 等待一段時間以讓服務啟動
        try:
            stdout, stderr = process.communicate(timeout=10)
            print(f"[STDOUT]\n{stdout}")
            if stderr:
                print(f"[STDERR]\n{stderr}")
        except subprocess.TimeoutExpired:
            # 如果超時，說明服務可能已在運行
            print("[INFO] 服務可能已在運行，請檢查 http://localhost:3000/status")
            process.kill()
            
        return process.returncode
    except Exception as e:
        print(f"[ERROR] 啟動服務時發生錯誤: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())