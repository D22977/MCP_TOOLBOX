#!/usr/bin/env python3
"""
修復 llm_query_executor.py 的 Python 路徑問題 (標準工具實現)

此腳本已轉換為標準的 MCP 工具，用於修復 `llm_query_executor.py` 中的 Python 路徑問題。
"""

import sys
import os
import subprocess
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class LLMQueryExecutorPathFixer(MCPStandardTool):
    """LLM Query Executor Path Fixer，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "LLM Query Executor Path Fixer", description: str = "修復 llm_query_executor.py 的 Python 路徑問題", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        self.script_path = Path(r"C:\dev\bmad-api-service\mcp-scripts\llm_query_executor.py")
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        if not self.script_path.exists():
            print(f"[TOOL] 錯誤: 找不到腳本文件 {self.script_path}")
            return False
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：修復 llm_query_executor.py 的導入路徑問題。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print(f"[TOOL] 開始修復 {self.script_path.name} 的 Python 路徑問題...")
            
            success = self._fix_llm_script_imports()
            
            if not success:
                return {"success": False, "error": "修復導入失敗"}
            
            test_success = self._test_llm_script()
            
            if test_success:
                return {
                    "success": True,
                    "message": "修復完成。請重新啟動 BMAD API Service 並測試 LLM 功能。"
                }
            else:
                return {
                    "success": False,
                    "error": "腳本測試失敗。"
                }
                
        except Exception as e:
            error_msg = f"修復 {self.script_path.name} 的 Python 路徑問題時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _fix_llm_script_imports(self):
        """修復 llm_query_executor.py 的導入問題"""
        print(f"[TOOL] 修復 {self.script_path.name} 的導入路徑...")
        
        if not self.script_path.exists():
            print(f"[TOOL] 錯誤: 找不到腳本文件 {self.script_path}")
            return False
        
        # 讀取原始腳本內容
        with open(self.script_path, 'r', encoding='utf-8') as f:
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
            print(f"[TOOL] 已更新 {self.script_path.name} 的導入路徑")
        else:
            # 如果找不到確切的舊塊，嘗試更寬鬆的匹配
            # 這只是示例，實際情況可能需要更精確的匹配
            print(f"[TOOL] 警告: 未找到預期的舊導入塊，請手動檢查腳本 {self.script_path.name}。")
            return False
        
        # 寫入修改後的內容
        with open(self.script_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"[TOOL] 已更新腳本文件: {self.script_path}")
        return True

    def _test_llm_script(self):
        """測試修復後的腳本"""
        print(f"[TOOL] 測試修復後的腳本 {self.script_path.name}...")
        
        if not self.script_path.exists():
            print(f"[TOOL] 錯誤: 找不到腳本文件 {self.script_path}")
            return False
        
        # 準備測試環境變數
        env = os.environ.copy()
        env['GOOGLE_API_KEY'] = 'dummy_key_for_testing'  # 提供一個假的密鑰來通過檢查
        
        try:
            # 執行腳本進行語法檢查
            result = subprocess.run([
                sys.executable, '-m', 'py_compile', str(self.script_path)
            ], capture_output=True, text=True, env=env)
            
            if result.returncode == 0:
                print(f"[TOOL] 腳本 {self.script_path.name} 語法檢查通過")
                return True
            else:
                print(f"[TOOL] 腳本 {self.script_path.name} 語法檢查失敗: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"[TOOL] 測試腳本 {self.script_path.name} 時發生錯誤: {e}")
            return False

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
llm_query_executor_path_fixer = LLMQueryExecutorPathFixer()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    fixer = LLMQueryExecutorPathFixer()
    if fixer.initialize():
        result = fixer.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")