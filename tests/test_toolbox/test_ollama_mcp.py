#!/usr/bin/env python3
"""
Ollama MCP 子模組測試腳本
用於驗證 Ollama MCP 工具是否正確安裝和配置
"""

import asyncio
import sys
import os

# 設置環境變量以解決編碼問題
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 添加當前目錄和 MCP_Toolbox 到路徑
current_dir = os.path.dirname(os.path.abspath(__file__))
mcp_toolbox_path = os.path.join(current_dir, 'MCP_Toolbox')
sys.path.insert(0, current_dir)
sys.path.insert(0, mcp_toolbox_path)

def check_ollama_service():
    """檢查 Ollama 服務是否運行"""
    try:
        import httpx
    except ImportError:
        print("[ERROR] 未安裝 httpx 庫，請運行: pip install httpx")
        return False
    
    try:
        # 默認 Ollama 服務地址
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        client = httpx.Client()
        response = client.get(f"{base_url}/api/tags", timeout=10)
        response.raise_for_status()
        print("[OK] Ollama 服務正在運行")
        return True
    except Exception as e:
        print(f"[ERROR] Ollama 服務未運行或無法訪問: {e}")
        return False

async def test_ollama_mcp():
    """測試 Ollama MCP 工具"""
    try:
        # 導入 Ollama MCP 工具
        from tools.ollama_mcp import OllamaMCP
        
        # 創建 Ollama MCP 實例
        ollama = OllamaMCP()
        print("[OK] Ollama MCP 工具導入成功")
        
        # 測試列出模型
        print("\n[TEST] 測試列出模型...")
        models = await ollama.list_models()
        if models:
            print(f"[OK] 成功獲取模型列表，共 {len(models)} 個模型")
            for model in models[:3]:  # 顯示前3個
                print(f"  - {model['name']}")
        else:
            print("[WARNING] 未獲取到模型列表")
        
        # 測試生成文本
        print("\n[TEST] 測試文本生成...")
        response = await ollama.generate_response("Hello, what is your name?")
        if response["success"]:
            print("[OK] 文本生成測試成功")
            print(f"   回應: {response['response'][:100]}...")
        else:
            print(f"[ERROR] 文本生成測試失敗: {response.get('error', 'Unknown error')}")
        
        # 關閉連接
        await ollama.close()
        return True
        
    except ImportError as e:
        print(f"[ERROR] 導入 Ollama MCP 工具失敗: {e}")
        print("[INFO] 請確保您在項目的根目錄下運行此腳本")
        return False
    except Exception as e:
        print(f"[ERROR] 測試 Ollama MCP 工具時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main_async():
    """異步主函數"""
    print("[TEST] Ollama MCP 子模組測試")
    print("=" * 40)
    
    # 檢查 Ollama 服務
    if not check_ollama_service():
        print("\n[INFO] 請確保:")
        print("   1. Ollama 已安裝 (https://ollama.com)")
        print("   2. Ollama 服務正在運行")
        print("   3. 至少有一個模型已拉取 (例如: ollama pull llama3)")
        return 1
    
    # 測試 Ollama MCP 工具
    print("\n[TEST] 測試 Ollama MCP 工具...")
    try:
        success = await test_ollama_mcp()
        if success:
            print("\n[SUCCESS] Ollama MCP 子模組測試成功!")
            print("[OK] 您現在可以使用 Ollama MCP 工具了")
            return 0
        else:
            print("\n[ERROR] Ollama MCP 子模組測試失敗")
            return 1
    except Exception as e:
        print(f"\n[ERROR] 測試過程中發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return 1

def main():
    """主函數"""
    try:
        return asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\n\n[WARNING] 測試被用戶中斷")
        return 1
    except Exception as e:
        print(f"\n[ERROR] 主程序執行錯誤: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)