#!/usr/bin/env python3
"""
資料庫管理工具 (標準接口實現)
處理 SQLite 資料庫操作。
"""

from core.mcp_standard_tool import MCPStandardTool
from typing import Any, Dict, Optional
import sqlite3

class DatabaseManager(MCPStandardTool):
    """資料庫管理器，實現標準工具接口"""

    def __init__(self, name: str = "資料庫管理器", description: str = "處理 SQLite 資料庫操作", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        self.connection = None
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具，這裡不需要特殊初始化。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        # 連接可以延遲到實際使用時再建立
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行資料庫相關操作。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        params = params or {}
        
        try:
            if task == "connect":
                db_path = params.get("db_path", ":memory:")
                return {"success": self.connect(db_path), "message": f"連接到資料庫: {db_path}"}
                
            elif task == "execute_query":
                query = params.get("query")
                if not query:
                    return {"success": False, "error": "execute_query 操作需要 query 參數"}
                result = self.execute_query(query)
                return {"success": True, "data": result}
                
            elif task == "store_data":
                table = params.get("table")
                data = params.get("data")
                if not all([table, data]):
                    return {"success": False, "error": "store_data 操作需要 table, data 參數"}
                result = self.store_data(table, data)
                return {"success": True, "data": result}
                
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        """
        清理資源，關閉資料庫連接。
        """
        if self.connection:
            self.connection.close()
            self.connection = None
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

    # --- 以下為原有的 DatabaseManager API 方法 ---
    
    def connect(self, db_path):
        """連接到資料庫"""
        try:
            print(f"[TOOL] 連接到資料庫: {db_path}")
            self.connection = sqlite3.connect(db_path)
            return True
        except Exception as e:
            print(f"[TOOL] 連接資料庫失敗: {e}")
            return False

    def execute_query(self, query):
        """執行查詢"""
        if not self.connection:
            return "錯誤: 尚未建立資料庫連接"
        try:
            print(f"[TOOL] 執行查詢: {query}")
            cursor = self.connection.cursor()
            cursor.execute(query)
            # 獲取列名
            column_names = [description[0] for description in cursor.description] if cursor.description else []
            # 獲取所有結果
            rows = cursor.fetchall()
            # 將結果轉換為字典列表
            result = [dict(zip(column_names, row)) for row in rows]
            return result
        except Exception as e:
            print(f"[TOOL] 查詢執行失敗: {e}")
            return f"查詢失敗: {e}"

    def store_data(self, table, data):
        """儲存資料"""
        if not self.connection:
            return "錯誤: 尚未建立資料庫連接"
        try:
            print(f"[TOOL] 儲存資料到表: {table}")
            cursor = self.connection.cursor()
            
            # 準備 INSERT 語句
            columns = ', '.join(data.keys())
            placeholders = ', '.join('?' * len(data))
            sql = f'INSERT OR REPLACE INTO {table} ({columns}) VALUES ({placeholders})'
            
            cursor.execute(sql, tuple(data.values()))
            self.connection.commit()
            return "資料儲存成功"
        except Exception as e:
            print(f"[TOOL] 資料儲存失敗: {e}")
            return f"資料儲存失敗: {e}"

# 工具實例 (為了兼容舊的導入方式)
database_manager = DatabaseManager()