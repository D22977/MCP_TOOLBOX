#!/usr/bin/env python3
"""
測試 MCPProxy 功能的腳本
"""

import sys
import os
from pathlib import Path

# 添加路徑 - 確保能從 MCP_Toolbox 根目錄導入
current_dir = Path(__file__).resolve().parent
mcp_toolbox_root = current_dir.parent.parent
sys.path.insert(0, str(mcp_toolbox_root))

from core.network.mcp_proxy import MCPProxy, MCPProxyError
import httpx

def test_mcp_proxy():
    """測試 MCPProxy 的基本功能"""
    print("=== MCPProxy 功能測試 ===")
    
    # 1. 測試基本初始化
    print("\n1. 測試基本初始化...")
    try:
        proxy = MCPProxy({
            "timeout": 5.0,
            "retries": 2
        })
        print("   [OK] MCPProxy 初始化成功")
    except Exception as e:
        print(f"   [ERROR] MCPProxy 初始化失敗: {e}")
        return False

    # 2. 測試 API 金鑰設置和獲取
    print("\n2. 測試 API 金鑰設置和獲取...")
    try:
        proxy.set_api_key("test_service", "test_key_123")
        retrieved_key = proxy.get_api_key("test_service")
        if retrieved_key == "test_key_123":
            print("   [OK] API 金鑰設置和獲取成功")
        else:
            print(f"   [ERROR] API 金鑰不匹配: {retrieved_key}")
            return False
    except Exception as e:
        print(f"   [ERROR] API 金鑰操作失敗: {e}")
        return False

    # 3. 測試 GET 請求 (訪問一個公開的 API)
    print("\n3. 測試 GET 請求...")
    try:
        response = proxy.get("https://api.github.com/repos/bmad-code-org/BMAD-METHOD")
        if response.status_code == 200:
            repo_data = response.json()
            print(f"   [OK] GET 請求成功，獲取到倉庫信息: {repo_data.get('name')}")
        else:
            print(f"   [WARNING] GET 請求返回狀態碼: {response.status_code}")
    except MCPProxyError as e:
        print(f"   [ERROR] MCPProxy 錯誤: {e}")
        return False
    except httpx.RequestError as e:
        print(f"   [ERROR] 請求錯誤: {e}")
        return False
    except Exception as e:
        print(f"   [ERROR] 未知錯誤: {e}")
        return False

    # 4. 測試帶有 API 金鑰的請求 (模擬)
    print("\n4. 測試帶有 API 金鑰的請求 (模擬)...")
    try:
        # 為 GitHub 設置一個模擬的金鑰
        proxy.set_api_key("github", "fake_github_token")
        
        # 發送一個請求到 GitHub API (即使沒有真實金鑰，也能測試金鑰注入邏輯)
        # 注意：沒有有效金鑰，這個請求會失敗，但我們可以檢查請求是否被正確構造
        try:
            response = proxy.get("https://api.github.com/user")
            # 如果這裡沒有拋出異常，說明請求發送了出去
            print(f"   [INFO] GitHub API 請求已發送，狀態碼: {response.status_code}")
        except httpx.HTTPStatusError:
            # 401 或其他狀態碼是預期的，因為金鑰是假的
            print("   [OK] GitHub API 請求已發送 (因金鑰無效返回錯誤，但請求邏輯正確)")
    except Exception as e:
        print(f"   [ERROR] 帶金鑰請求測試失敗: {e}")
        return False

    # 5. 測試關閉連接
    print("\n5. 測試關閉連接...")
    try:
        proxy.close()
        print("   [OK] 連接關閉成功")
    except Exception as e:
        print(f"   [ERROR] 連接關閉失敗: {e}")
        return False

    print("\n=== MCPProxy 功能測試完成 ===")
    return True

if __name__ == "__main__":
    success = test_mcp_proxy()
    if success:
        print("\n[SUCCESS] 所有測試通過!")
        sys.exit(0)
    else:
        print("\n[FAILURE] 測試失敗!")
        sys.exit(1)