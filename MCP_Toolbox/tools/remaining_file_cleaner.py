#!/usr/bin/env python3
"""
強制清理殘留檔案和目錄腳本 (標準工具實現)
"""

import os
import shutil
import stat
import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class RemainingFileCleaner(MCPStandardTool):
    """Remaining File Cleaner，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Remaining File Cleaner", description: str = "強制清理殘留檔案和目錄", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：強制清理殘留的檔案和目錄。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 殘留的目錄
            remaining_dirs = [
                'crewai_latest',
                'forevervm',
                'langgraph-bigtool',
                'mcp-text-editor',
                'mcp_code_executor',
                'mcp_diff_editor',
                'PluginMover',
                'pydantic-ai',
                'serena',
                'temp_mcp_installer',
                'temp_mcp_text_editor',
                'temp_trash',
                'workspace'
            ]
            
            removed_dirs = 0
            failed_dirs = 0
            
            print("[TOOL] 開始強制清理殘留的目錄...")
            
            # 強制刪除目錄
            for dir_name in remaining_dirs:
                dir_path = Path(dir_name)
                if dir_path.exists():
                    try:
                        # 強制刪除目錄及其內容
                        shutil.rmtree(dir_path, onerror=self._force_remove_readonly)
                        print(f"[TOOL] 強制刪除目錄: {dir_name}")
                        removed_dirs += 1
                    except Exception as e:
                        print(f"[TOOL] 強制刪除失敗 {dir_name}: {e}")
                        failed_dirs += 1
                else:
                    print(f"[TOOL] 目錄不存在: {dir_name}")
            
            result_msg = (
                f"強制清理結果:\n"
                f"   刪除目錄: {removed_dirs} 個\n"
                f"   失敗目錄: {failed_dirs} 個"
            )
            print(f"[TOOL] \n{result_msg}")
            
            return {
                "success": True,
                "message": result_msg,
                "data": {
                    "removed_dirs": removed_dirs,
                    "failed_dirs": failed_dirs
                }
            }
                
        except Exception as e:
            error_msg = f"強制清理殘留檔案和目錄時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _force_remove_readonly(self, func, path, excinfo):
        """處理唯讀檔案的刪除"""
        os.chmod(path, stat.S_IWRITE)
        func(path)

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
remaining_file_cleaner = RemainingFileCleaner()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    cleaner = RemainingFileCleaner()
    if cleaner.initialize():
        result = cleaner.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")