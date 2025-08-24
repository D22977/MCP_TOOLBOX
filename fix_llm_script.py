#!/usr/bin/env python3
"""
修復 llm_query_executor.py 的 Python 路徑問題
"""

import sys
import os
import subprocess
from pathlib import Path

def fix_llm_script_imports():
    """修復 llm_query_executor.py 的導入問題"""
    script_path = Path(r"C:\dev\bmad-api-service\mcp-scripts\llm_query_executor.py")
    
    if not script_path.exists():
        print(f"[FIX] 錯誤: 找不到腳本文件 {script_path}")
        return False
    
    # 讀取原始腳本內容
    with open(script_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改導入路徑
    # 移除舊的導入嘗試部分
    old_import_block = '''# Import the AgentHost from the tool_search_api service.
# We need to adjust the import path to be relative to the MCP_Toolbox directory
try:
    # Add the MCP_Toolbox directory to sys.path
    mcp_toolbox_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'MCP_Toolbox'))
    if mcp_toolbox_path not in sys.path:
        sys.path.insert(0, mcp_toolbox_path)
    
    # Now we can import from services.tool_search_api
    from services.tool_search_api.agent_host import AgentHost
except ImportError as e:
    print(f"Error importing AgentHost: {e}", file=sys.stderr)
    print("Please ensure MCP_Toolbox is correctly added to the Python path (PYTHONPATH).", file=sys.stderr)
    sys.exit(1)'''
    
    # 新的導入方式
    new_import_block = '''# --- Import MCP_Toolbox and AgentHost ---
# Add the MCP_Toolbox directory to sys.path
mcp_toolbox_parent = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
mcp_toolbox_path = os.path.join(mcp_toolbox_parent, 'MCP_Toolbox')
if mcp_toolbox_path not in sys.path:
    sys.path.insert(0, mcp_toolbox_path)

# Import AgentHost from the correct location
try:
    # Assuming AgentHost is now directly in MCP_Toolbox or a known subdirectory
    # Let's check if we have the implement_agent_host.py script in the parent directory
    agent_host_script_path = os.path.join(mcp_toolbox_parent, 'implement_agent_host.py')
    if os.path.exists(agent_host_script_path):
        # We can import the AgentHost class from this script
        import importlib.util
        spec = importlib.util.spec_from_file_location("implement_agent_host", agent_host_script_path)
        agent_host_module = importlib.util.module_from_spec(spec)
        sys.modules["implement_agent_host"] = agent_host_module
        spec.loader.exec_module(agent_host_module)
        AgentHost = agent_host_module.AgentHost
        print("AgentHost imported from implement_agent_host.py", file=sys.stderr)
    else:
        # Fallback to trying to import from MCP_Toolbox directly (if it's installed as a package)
        # This might not work if it's not a proper package, but let's try
        from implement_agent_host import AgentHost
        print("AgentHost imported from MCP_Toolbox package", file=sys.stderr)
except ImportError as e:
    print(f"Error importing AgentHost: {e}", file=sys.stderr)
    print("Please ensure MCP_Toolbox and implement_agent_host.py are correctly located.", file=sys.stderr)
    sys.exit(1)'''
    
    # 替換內容
    if old_import_block in content:
        content = content.replace(old_import_block, new_import_block)
    else:
        # 如果找不到確切的舊塊，嘗試更寬鬆的匹配
        # 這只是示例，實際情況可能需要更精確的匹配
        print("[FIX] 警告: 未找到預期的舊導入塊，請手動檢查腳本。")
        return False
    
    # 寫入修改後的內容
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[FIX] 已更新腳本文件: {script_path}")
    return True

def test_llm_script():
    """測試修復後的腳本"""
    script_path = Path(r"C:\dev\bmad-api-service\mcp-scripts\llm_query_executor.py")
    
    if not script_path.exists():
        print(f"[TEST] 錯誤: 找不到腳本文件 {script_path}")
        return False
    
    # 準備測試環境變量
    env = os.environ.copy()
    env['GOOGLE_API_KEY'] = 'dummy_key_for_testing'  # 提供一個假的密鑰來通過檢查
    
    try:
        # 執行腳本進行語法檢查
        result = subprocess.run([
            sys.executable, '-m', 'py_compile', str(script_path)
        ], capture_output=True, text=True, env=env)
        
        if result.returncode == 0:
            print("[TEST] 腳本語法檢查通過")
            return True
        else:
            print(f"[TEST] 腳本語法檢查失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"[TEST] 測試腳本時發生錯誤: {e}")
        return False

def main():
    """主函數"""
    print("[FIX] 開始修復 llm_query_executor.py 的 Python 路徑問題...")
    
    # 1. 修復導入
    if not fix_llm_script_imports():
        print("[FIX] 修復導入失敗")
        return
    
    # 2. 測試腳本
    if not test_llm_script():
        print("[FIX] 腳本測試失敗")
        return
    
    print("[FIX] 修復完成。請重新啟動 BMAD API Service 並測試 LLM 功能。")

if __name__ == "__main__":
    main()