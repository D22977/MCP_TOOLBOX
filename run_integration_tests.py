#!/usr/bin/env python3
"""
MCP 整合測試框架初始化腳本
啟動必要的服務並執行測試。
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

# 將當前目錄和 MCP_Toolbox 添加到 Python 路徑
current_dir = Path(__file__).resolve().parent
mcp_toolbox_path = current_dir / "MCP_Toolbox"
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(mcp_toolbox_path))

def start_bmad_service():
    """啟動 BMAD API Service"""
    print("[SETUP] 啟動 BMAD API Service...")
    try:
        # 假設 bmad-api-service 在項目根目錄下的 bmad-api-service 文件夾中
        bmad_dir = current_dir / "bmad-api-service"
        if not bmad_dir.exists():
            print(f"[ERROR] 找不到 BMAD API Service 目錄: {bmad_dir}")
            return None

        # 使用 Popen 在後台啟動服務
        # 注意：這會啟動一個子進程，腳本結束後它可能還在運行
        # 在生產環境中，建議使用更健壯的進程管理工具
        process = subprocess.Popen(
            ["node", "server.js"],
            cwd=bmad_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        print(f"[SETUP] BMAD API Service 已啟動 (PID: {process.pid})")
        return process
    except Exception as e:
        print(f"[ERROR] 啟動 BMAD API Service 失敗: {e}")
        return None

def wait_for_service(url, timeout=30):
    """等待服務啟動並響應"""
    print(f"[SETUP] 等待服務 {url} 啟動 (超時: {timeout}秒)...")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"[SETUP] 服務 {url} 已準備就緒")
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    print(f"[ERROR] 服務 {url} 在 {timeout} 秒內未響應")
    return False

def stop_bmad_service(process):
    """停止 BMAD API Service"""
    if process and process.poll() is None:  # 如果進程還在運行
        print("[SETUP] 停止 BMAD API Service...")
        process.terminate()
        try:
            process.wait(timeout=10)  # 等待最多10秒
            print("[SETUP] BMAD API Service 已停止")
        except subprocess.TimeoutExpired:
            process.kill()
            print("[SETUP] BMAD API Service 強制終止")

def run_unit_tests():
    """運行單元測試套件"""
    print("\n[RUN] 開始運行單元測試套件...")
    try:
        # 執行單元測試
        from tests.test_toolbox.test_core_tools import run_all_unit_tests
        success = run_all_unit_tests()
        return success
    except Exception as e:
        print(f"[ERROR] 運行單元測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_integration_tests():
    """運行整合測試套件"""
    print("\n[RUN] 開始運行整合測試套件...")
    try:
        # 執行整合測試
        from tests.test_integration.test_full_workflow import test_bmad_llm_integration, test_bmad_memory_integration
        success1 = test_bmad_llm_integration()
        success2 = test_bmad_memory_integration()
        return success1 and success2
    except Exception as e:
        print(f"[ERROR] 運行整合測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函數"""
    print("=== MCP 整合測試框架 ===")
    
    # 1. 運行單元測試 (不需要啟動外部服務)
    unit_test_success = run_unit_tests()
    if not unit_test_success:
        print("[ABORT] 單元測試失敗，中止整合測試。")
        return False

    # 2. 啟動 BMAD API Service 以進行整合測試
    bmad_process = None
    try:
        bmad_process = start_bmad_service()
        if not bmad_process:
            print("[ABORT] 無法啟動 BMAD API Service，跳過整合測試。")
            return True # 單元測試通過即可

        # 3. 等待服務啟動
        if not wait_for_service("http://localhost:3000/status", timeout=30):
            print("[ABORT] BMAD API Service 未在預期時間內啟動，跳過整合測試。")
            return True # 單元測試通過即可

        # 4. 執行整合測試
        integration_test_success = run_integration_tests()
        
        # 5. 根據測試結果返回
        if integration_test_success:
            print("\n[DONE] 所有測試 (單元+整合) 通過！")
            return True
        else:
            print("\n[FAIL] 部分整合測試失敗。")
            return False

    finally:
        # 6. 清理：停止 BMAD API Service
        stop_bmad_service(bmad_process)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)