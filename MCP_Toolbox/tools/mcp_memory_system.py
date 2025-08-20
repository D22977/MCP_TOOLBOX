#!/usr/bin/env python3
"""
記憶系統工具 (標準接口實現)
處理 AI agent 的記憶管理，支持持久化儲存和語義檢索。
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from core.mcp_standard_tool import MCPStandardTool

class MCPMemorySystem(MCPStandardTool):
    """MCP 記憶系統，實現標準工具接口"""

    def __init__(self, name: str = "MCP 記憶系統", description: str = "處理 AI agent 的記憶管理，支持持久化儲存和語義檢索。", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        self.db_path = self.config.get("db_path", "mcp_memory.db")
        print(f"[TOOL] {self.name} 已初始化")


    def initialize(self) -> bool:
        """
        初始化資料庫。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        try:
            self._init_db()
            self.initialized = True
            print(f"[TOOL] {self.name} 初始化成功")
            return True
        except Exception as e:
            print(f"[TOOL] {self.name} 初始化失敗: {e}")
            return False

    def _init_db(self):
        """初始化資料庫"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行記憶相關操作。
        這是一個通用的執行入口，根據 task 的不同執行不同操作。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        params = params or {}
        
        try:
            if task == "store":
                category = params.get("category")
                key = params.get("key")
                value = params.get("value")
                metadata = params.get("metadata")
                importance = params.get("importance", 5)
                
                if not all([category, key, value]):
                    return {"success": False, "error": "store 操作需要 category, key, value 參數"}
                    
                success = self.store_memory(category, key, value, metadata, importance)
                return {"success": success, "message": "記憶儲存成功" if success else "記憶儲存失敗"}
                
            elif task == "retrieve":
                category = params.get("category")
                key = params.get("key")
                
                if not all([category, key]):
                    return {"success": False, "error": "retrieve 操作需要 category, key 參數"}
                    
                value = self.retrieve_memory(category, key)
                return {"success": True, "data": value}
                
            elif task == "search":
                query = params.get("query", "")
                category = params.get("category")
                min_importance = params.get("min_importance", 1)
                
                results = self.search_memories(query, category, min_importance)
                return {"success": True, "data": results}
                
            elif task == "list":
                category = params.get("category")
                results = self.list_memories(category)
                return {"success": True, "data": results}
                
            elif task == "delete":
                category = params.get("category")
                key = params.get("key")
                
                if not all([category, key]):
                    return {"success": False, "error": "delete 操作需要 category, key 參數"}
                    
                success = self.delete_memory(category, key)
                return {"success": success, "message": "記憶刪除成功" if success else "記憶刪除失敗"}
                
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        """
        清理資源。
        """
        # sqlite3 不需要特殊的清理
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

    # --- 以下為原有的 MCPMemorySystem API 方法 ---
    
    def store_memory(self, category: str, key: str, value: Any, metadata: Optional[Dict] = None, importance: int = 5) -> bool:
        """
        儲存記憶
        """
        try:
            # 準備元數據
            meta = metadata or {}
            meta['importance'] = importance
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 檢查是否已存在
            cursor.execute('SELECT id FROM memories WHERE category = ? AND key = ?', (category, key))
            existing = cursor.fetchone()
            
            if existing:
                # 更新現有記憶
                cursor.execute('''
                    UPDATE memories 
                    SET value = ?, metadata = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE category = ? AND key = ?
                ''', (json.dumps(value, ensure_ascii=False), json.dumps(meta, ensure_ascii=False), category, key))
            else:
                # 插入新記憶
                cursor.execute('''
                    INSERT INTO memories (category, key, value, metadata)
                    VALUES (?, ?, ?, ?)
                ''', (category, key, json.dumps(value, ensure_ascii=False), json.dumps(meta, ensure_ascii=False)))
            
            conn.commit()
            conn.close()
            
            print(f"[TOOL] 儲存記憶: {category}/{key}")
            return True
        except Exception as e:
            print(f"[TOOL] 儲存記憶失敗: {e}")
            return False

    def retrieve_memory(self, category: str, key: str) -> Any:
        """
        檢索記憶
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM memories WHERE category = ? AND key = ?', (category, key))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                value = json.loads(row[0])
                print(f"[TOOL] 檢索記憶: {category}/{key}")
                return value
            else:
                print(f"[TOOL] 未找到記憶: {category}/{key}")
                return None
        except Exception as e:
            print(f"[TOOL] 檢索記憶失敗: {e}")
            return None

    def search_memories(self, query: str, category: Optional[str] = None, min_importance: int = 1) -> List[Dict]:
        """
        搜尋記憶 (基於鍵和分類)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            sql = '''
                SELECT category, key, value, metadata, created_at, updated_at
                FROM memories
                WHERE (key LIKE ? OR category LIKE ?)
                AND json_extract(metadata, '$.importance') >= ?
            '''
            params = [f'%{query}%', f'%{query}%', min_importance]
            
            if category:
                sql += ' AND category = ?'
                params.append(category)
                
            sql += ' ORDER BY json_extract(metadata, "$.importance") DESC, updated_at DESC'
            
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            conn.close()
            
            results = []
            for row in rows:
                results.append({
                    'category': row[0],
                    'key': row[1],
                    'value': json.loads(row[2]),
                    'metadata': json.loads(row[3]) if row[3] else {},
                    'created_at': row[4],
                    'updated_at': row[5]
                })
            
            print(f"[TOOL] 搜尋記憶: '{query}', 找到 {len(results)} 條記錄")
            return results
        except Exception as e:
            print(f"[TOOL] 搜尋記憶失敗: {e}")
            return []

    def list_memories(self, category: Optional[str] = None) -> List[Dict]:
        """
        列出記憶
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if category:
                cursor.execute('''
                    SELECT category, key, metadata, created_at, updated_at
                    FROM memories
                    WHERE category = ?
                    ORDER BY updated_at DESC
                ''', (category,))
            else:
                cursor.execute('''
                    SELECT category, key, metadata, created_at, updated_at
                    FROM memories
                    ORDER BY category, updated_at DESC
                ''')
                
            rows = cursor.fetchall()
            conn.close()
            
            results = []
            for row in rows:
                results.append({
                    'category': row[0],
                    'key': row[1],
                    'metadata': json.loads(row[2]) if row[2] else {},
                    'created_at': row[3],
                    'updated_at': row[4]
                })
            
            return results
        except Exception as e:
            print(f"[TOOL] 列出記憶失敗: {e}")
            return []

    def delete_memory(self, category: str, key: str) -> bool:
        """
        刪除記憶
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM memories WHERE category = ? AND key = ?', (category, key))
            changes = cursor.rowcount
            conn.commit()
            conn.close()
            
            if changes > 0:
                print(f"[TOOL] 刪除記憶: {category}/{key}")
                return True
            else:
                print(f"[TOOL] 未找到要刪除的記憶: {category}/{key}")
                return False
        except Exception as e:
            print(f"[TOOL] 刪除記憶失敗: {e}")
            return False

# 工具實例 (為了兼容舊的導入方式)
mcp_memory_system = MCPMemorySystem()