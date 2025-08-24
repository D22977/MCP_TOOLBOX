#!/usr/bin/env python3
"""
檢查資料庫表腳本 (標準工具實現)
"""

import sqlite3
import os
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class DatabaseTableChecker(MCPStandardTool):
    """Database Table Checker，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Database Table Checker", description: str = "檢查資料庫表", config: dict = None):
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
        執行工具的主要功能：檢查資料庫表。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                - 'db_path' (str): 資料庫文件路徑。默認為 'excel_reports.db'。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 獲取資料庫路徑
            db_path = (params or {}).get('db_path', r'C:\dev\excel_reports.db')
            print(f"[TOOL] Checking database at: {db_path}")
            
            if not os.path.exists(db_path):
                return {"success": False, "error": "Database file does not exist."}
            
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                print("[TOOL] Connection successful.")
                
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                table_list = []
                if tables:
                    print("[TOOL] Tables found:")
                    for table in tables:
                        print(f"[TOOL] - {table[0]}")
                        table_list.append(table[0])
                else:
                    print("[TOOL] No tables found in the database.")
                    
                conn.close()
                
                return {
                    "success": True,
                    "data": {
                        "tables": table_list
                    }
                }
                
            except Exception as e:
                error_msg = f"An error occurred: {e}"
                print(f"[TOOL] {error_msg}")
                return {"success": False, "error": error_msg}
                
        except Exception as e:
            error_msg = f"檢查資料庫表時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
database_table_checker = DatabaseTableChecker()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    checker = DatabaseTableChecker()
    if checker.initialize():
        result = checker.execute("")
        print("測試結果:", result)
    else:
        print("工具初始化失敗")