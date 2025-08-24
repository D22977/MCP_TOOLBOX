#!/usr/bin/env python3
"""
清理不需要的檔案和目錄腳本 (標準工具實現)
"""

import os
import shutil
from pathlib import Path
import sys

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class UnnecessaryFileCleaner(MCPStandardTool):
    \"\"\"Unnecessary File Cleaner，實現 MCP 標準工具接口\"\"\"

    def __init__(self, name: str = \"Unnecessary File Cleaner\", description: str = \"清理不需要的檔案和目錄\", config: dict = None):
        \"\"\"
        初始化工具。
        \"\"\"
        super().__init__(name, description, config)
        print(f\"[TOOL] {self.name} 已創建\")

    def initialize(self) -> bool:
        \"\"\"
        初始化工具。對於此工具，初始化總是成功。
        \"\"\"
        if self.initialized:
            print(f\"[TOOL] {self.name} 已經初始化\")
            return True
            
        self.initialized = True
        print(f\"[TOOL] {self.name} 初始化成功\")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        \"\"\"
        執行工具的主要功能：清理不需要的檔案和目錄。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        \"\"\"
        if not self.initialized:
            return {\"success\": False, \"error\": \"工具尚未初始化\"}
            
        try:
            # 需要刪除的目錄
            dirs_to_remove = [
                '-p',
                '.kiro',
                '.mcp_venv',
                '.oxy_venv',
                '.roo',
                'cache_dir',
                'crewai_latest',
                'forevervm',
                'langgraph-bigtool',
                'mcp-text-editor',
                'mcp_code_executor',
                'mcp_diff_editor',
                'node_modules',
                'PluginMover',
                'pydantic-ai',
                'serena',
                'sqlite-tools',
                'temp',
                'temp_cleanup',
                'temp_mcp_installer',
                'temp_mcp_text_editor',
                'temp_trash',
                'workspace',
                '__pycache__',
                'RovoDev_Workspace'
            ]
            
            # 需要刪除的檔案
            files_to_remove = [
                '.mcp_memory.json',
                'clone_with_toolbox.py',
                'CREWAI_INTEGRATION_REPORT.md',
                'FINAL_PLAN.md',
                'HANDOVER_PLAN.md',
                'MCP_CREW_ARCHITECTURE.md',
                'OXYGENT_INTEGRATION_PLAN.md',
                'OXYGENT_MCP_整合完成計劃.md',
                'OXYGENT_整合完成計劃.md',
                'SYSTEM_MERGE_PLAN.md',
                'git_mcp_server.py',
                'oxy_mcp_bridge.py',
                'record_merge_plan_memory.py',
                'run_mcp_crew.py',
                'mcp_conversion_result.txt',
                'test_mcp_output.txt',
                'tmp_rovodev_add_cli_workaround_memory.py',
                'tmp_rovodev_test_mcp_agent_python.py'
            ]
            
            removed_dirs = 0
            failed_dirs = 0
            removed_files = 0
            failed_files = 0
            
            print(\"[TOOL] 開始清理不需要的檔案和目錄...\")
            
            # 刪除目錄
            for dir_name in dirs_to_remove:
                dir_path = Path(dir_name)
                if dir_path.exists():
                    try:
                        if dir_path.is_dir():
                            shutil.rmtree(dir_path)
                            print(f\"[TOOL] 刪除目錄: {dir_name}\")
                            removed_dirs += 1
                        else:
                            dir_path.unlink()
                            print(f\"[TOOL] 刪除檔案: {dir_name}\")
                            removed_files += 1
                    except Exception as e:
                        print(f\"[TOOL] 刪除失敗 {dir_name}: {e}\")
                        failed_dirs += 1
                else:
                    print(f\"[TOOL] 目錄不存在: {dir_name}\")
            
            # 刪除檔案
            for file_name in files_to_remove:
                file_path = Path(file_name)
                if file_path.exists():
                    try:
                        file_path.unlink()
                        print(f\"[TOOL] 刪除檔案: {file_name}\")
                        removed_files += 1
                    except Exception as e:
                        print(f\"[TOOL] 刪除失敗 {file_name}: {e}\")
                        failed_files += 1
                else:
                    print(f\"[TOOL] 檔案不存在: {file_name}\")
            
            result_msg = (
                f\"清理結果:\\n\"
                f\"   刪除目錄: {removed_dirs} 個\\n\"
                f\"   刪除檔案: {removed_files} 個\\n\"
                f\"   失敗目錄: {failed_dirs} 個\\n\"
                f\"   失敗檔案: {failed_files} 個\"
            )
            print(f\"[TOOL] \\n{result_msg}\")
            
            return {
                \"success\": True,
                \"message\": result_msg,
                \"data\": {
                    \"removed_dirs\": removed_dirs,
                    \"removed_files\": removed_files,
                    \"failed_dirs\": failed_dirs,
                    \"failed_files\": failed_files
                }
            }
                
        except Exception as e:
            error_msg = f\"清理不需要的檔案和目錄時發生錯誤: {e}\"
            print(f\"[TOOL] {error_msg}\")
            return {\"success\": False, \"error\": error_msg}

    def cleanup(self) -> bool:
        \"\"\"
        清理工具資源。
        \"\"\"
        self.initialized = False
        print(f\"[TOOL] {self.name} 資源已清理\")
        return True

# 為了兼容性，創建一個全局實例 (可選)
unnecessary_file_cleaner = UnnecessaryFileCleaner()

# 測試入口點
if __name__ == \"__main__\":
    # 僅用於獨立測試此模組
    cleaner = UnnecessaryFileCleaner()
    if cleaner.initialize():
        result = cleaner.execute(\"\")
        print(\"測試結果:\", result)
    else:
        print(\"工具初始化失敗\")