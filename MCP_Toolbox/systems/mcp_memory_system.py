#!/usr/bin/env python3
"""
MCP 記憶管理系統
整合 Mem0 OpenMemory 提供智能記憶功能
"""

import os
import json
import asyncio
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

try:
    from mem0 import Memory
    MEM0_AVAILABLE = True
except ImportError:
    MEM0_AVAILABLE = False
    print("[MCP] Mem0 未安裝，記憶功能將被禁用")


class MCPMemorySystem:
    """MCP 記憶管理系統"""
    
    def __init__(self):
        self.system_name = "MCP Memory System"
        self.version = "1.0.0"
        self.memory_enabled = MEM0_AVAILABLE
        
        # 記憶配置
        self.memory_config = {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "collection_name": "mcp_memories",
                    "host": "localhost",
                    "port": 6333
                }
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "gpt-4o-mini",
                    "temperature": 0.1
                }
            },
            "embedder": {
                "provider": "openai",
                "config": {
                    "model": "text-embedding-3-small"
                }
            }
        }
        
        # 初始化記憶系統
        if self.memory_enabled:
            try:
                self.memory = Memory.from_config(self.memory_config)
                print(f"[MCP] {self.system_name} v{self.version} 已啟動")
                print(f"[MCP] 記憶功能: 啟用")
            except Exception as e:
                print(f"[MCP] 記憶系統初始化失敗: {str(e)}")
                print("[MCP] 將使用本地記憶存儲")
                self.memory_enabled = False
                self._init_local_memory()
        else:
            self._init_local_memory()
    
    def _init_local_memory(self):
        """初始化本地記憶存儲"""
        self.local_memory_path = Path("MCP_Toolbox/data/local_memory.json")
        self.local_memory_path.parent.mkdir(parents=True, exist_ok=True)
        
        if not self.local_memory_path.exists():
            self.local_memory = {
                "memories": [],
                "metadata": {
                    "created": datetime.now().isoformat(),
                    "version": self.version
                }
            }
            self._save_local_memory()
        else:
            self._load_local_memory()
        
        print(f"[MCP] 本地記憶存儲已初始化: {self.local_memory_path}")
    
    def _load_local_memory(self):
        """載入本地記憶"""
        try:
            with open(self.local_memory_path, 'r', encoding='utf-8') as f:
                self.local_memory = json.load(f)
        except Exception as e:
            print(f"[MCP] 載入本地記憶失敗: {str(e)}")
            self.local_memory = {"memories": [], "metadata": {}}
    
    def _save_local_memory(self):
        """儲存本地記憶"""
        try:
            with open(self.local_memory_path, 'w', encoding='utf-8') as f:
                json.dump(self.local_memory, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[MCP] 儲存本地記憶失敗: {str(e)}")
    
    def add_memory(self, content: str, user_id: str = "mcp_system", 
                   metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """添加記憶"""
        try:
            if self.memory_enabled:
                # 使用 Mem0 添加記憶
                result = self.memory.add(
                    messages=content,
                    user_id=user_id,
                    metadata=metadata or {}
                )
                
                return {
                    "success": True,
                    "memory_id": result.get("id"),
                    "content": content,
                    "user_id": user_id,
                    "timestamp": datetime.now().isoformat(),
                    "provider": "mem0"
                }
            else:
                # 使用本地記憶
                memory_id = f"local_{len(self.local_memory['memories'])}"
                memory_entry = {
                    "id": memory_id,
                    "content": content,
                    "user_id": user_id,
                    "metadata": metadata or {},
                    "timestamp": datetime.now().isoformat(),
                    "provider": "local"
                }
                
                self.local_memory["memories"].append(memory_entry)
                self._save_local_memory()
                
                return {
                    "success": True,
                    "memory_id": memory_id,
                    "content": content,
                    "user_id": user_id,
                    "timestamp": memory_entry["timestamp"],
                    "provider": "local"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "content": content,
                "user_id": user_id
            }
    
    def search_memories(self, query: str, user_id: str = "mcp_system", 
                       limit: int = 10) -> List[Dict[str, Any]]:
        """搜尋記憶"""
        try:
            if self.memory_enabled:
                # 使用 Mem0 搜尋記憶
                results = self.memory.search(
                    query=query,
                    user_id=user_id,
                    limit=limit
                )
                
                return [
                    {
                        "id": result.get("id"),
                        "content": result.get("memory"),
                        "score": result.get("score", 0.0),
                        "metadata": result.get("metadata", {}),
                        "provider": "mem0"
                    }
                    for result in results
                ]
            else:
                # 使用本地記憶搜尋
                matching_memories = []
                query_lower = query.lower()
                
                for memory in self.local_memory["memories"]:
                    if (memory["user_id"] == user_id and 
                        query_lower in memory["content"].lower()):
                        matching_memories.append({
                            "id": memory["id"],
                            "content": memory["content"],
                            "score": 1.0,  # 簡單匹配分數
                            "metadata": memory["metadata"],
                            "timestamp": memory["timestamp"],
                            "provider": "local"
                        })
                
                return matching_memories[:limit]
                
        except Exception as e:
            print(f"[MCP] 搜尋記憶失敗: {str(e)}")
            return []
    
    def get_all_memories(self, user_id: str = "mcp_system") -> List[Dict[str, Any]]:
        """獲取所有記憶"""
        try:
            if self.memory_enabled:
                # 使用 Mem0 獲取所有記憶
                results = self.memory.get_all(user_id=user_id)
                
                return [
                    {
                        "id": result.get("id"),
                        "content": result.get("memory"),
                        "metadata": result.get("metadata", {}),
                        "created_at": result.get("created_at"),
                        "provider": "mem0"
                    }
                    for result in results
                ]
            else:
                # 使用本地記憶
                return [
                    {
                        "id": memory["id"],
                        "content": memory["content"],
                        "metadata": memory["metadata"],
                        "created_at": memory["timestamp"],
                        "provider": "local"
                    }
                    for memory in self.local_memory["memories"]
                    if memory["user_id"] == user_id
                ]
                
        except Exception as e:
            print(f"[MCP] 獲取記憶失敗: {str(e)}")
            return []
    
    def delete_memory(self, memory_id: str) -> Dict[str, Any]:
        """刪除記憶"""
        try:
            if self.memory_enabled:
                # 使用 Mem0 刪除記憶
                self.memory.delete(memory_id=memory_id)
                
                return {
                    "success": True,
                    "memory_id": memory_id,
                    "provider": "mem0"
                }
            else:
                # 使用本地記憶刪除
                original_count = len(self.local_memory["memories"])
                self.local_memory["memories"] = [
                    memory for memory in self.local_memory["memories"]
                    if memory["id"] != memory_id
                ]
                
                if len(self.local_memory["memories"]) < original_count:
                    self._save_local_memory()
                    return {
                        "success": True,
                        "memory_id": memory_id,
                        "provider": "local"
                    }
                else:
                    return {
                        "success": False,
                        "error": "記憶不存在",
                        "memory_id": memory_id
                    }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "memory_id": memory_id
            }
    
    def update_memory(self, memory_id: str, content: str) -> Dict[str, Any]:
        """更新記憶"""
        try:
            if self.memory_enabled:
                # 使用 Mem0 更新記憶
                result = self.memory.update(
                    memory_id=memory_id,
                    data=content
                )
                
                return {
                    "success": True,
                    "memory_id": memory_id,
                    "content": content,
                    "provider": "mem0"
                }
            else:
                # 使用本地記憶更新
                for memory in self.local_memory["memories"]:
                    if memory["id"] == memory_id:
                        memory["content"] = content
                        memory["updated_at"] = datetime.now().isoformat()
                        self._save_local_memory()
                        
                        return {
                            "success": True,
                            "memory_id": memory_id,
                            "content": content,
                            "provider": "local"
                        }
                
                return {
                    "success": False,
                    "error": "記憶不存在",
                    "memory_id": memory_id
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "memory_id": memory_id
            }
    
    def add_mcp_operation_memory(self, operation: str, result: Dict[str, Any], 
                                user_id: str = "mcp_system") -> Dict[str, Any]:
        """添加 MCP 操作記憶"""
        memory_content = f"""
MCP 操作記錄:
- 操作: {operation}
- 時間: {datetime.now().isoformat()}
- 結果: {result.get('status', 'unknown')}
- 詳情: {result.get('details', 'N/A')}
"""
        
        metadata = {
            "type": "mcp_operation",
            "operation": operation,
            "status": result.get('status', 'unknown'),
            "timestamp": datetime.now().isoformat()
        }
        
        return self.add_memory(memory_content, user_id, metadata)
    
    def add_excel_processing_memory(self, file_path: str, processing_result: Dict[str, Any],
                                   user_id: str = "excel_processor") -> Dict[str, Any]:
        """添加 Excel 處理記憶"""
        memory_content = f"""
Excel 處理記錄:
- 檔案: {file_path}
- 處理時間: {datetime.now().isoformat()}
- 狀態: {processing_result.get('status', 'unknown')}
- 記錄數: {processing_result.get('record_count', 0)}
- 品質分數: {processing_result.get('quality_score', 'N/A')}
"""
        
        metadata = {
            "type": "excel_processing",
            "file_path": file_path,
            "status": processing_result.get('status', 'unknown'),
            "record_count": processing_result.get('record_count', 0),
            "quality_score": processing_result.get('quality_score'),
            "timestamp": datetime.now().isoformat()
        }
        
        return self.add_memory(memory_content, user_id, metadata)
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """獲取記憶統計"""
        try:
            all_memories = self.get_all_memories()
            
            stats = {
                "total_memories": len(all_memories),
                "provider": "mem0" if self.memory_enabled else "local",
                "memory_types": {},
                "recent_memories": all_memories[-5:] if all_memories else [],
                "system_info": {
                    "name": self.system_name,
                    "version": self.version,
                    "memory_enabled": self.memory_enabled
                }
            }
            
            # 統計記憶類型
            for memory in all_memories:
                memory_type = memory.get("metadata", {}).get("type", "unknown")
                if memory_type not in stats["memory_types"]:
                    stats["memory_types"][memory_type] = 0
                stats["memory_types"][memory_type] += 1
            
            return stats
            
        except Exception as e:
            return {
                "error": str(e),
                "total_memories": 0,
                "provider": "error"
            }
    
    def export_memories(self, output_path: str, user_id: str = "mcp_system") -> Dict[str, Any]:
        """匯出記憶"""
        try:
            memories = self.get_all_memories(user_id)
            
            export_data = {
                "export_info": {
                    "timestamp": datetime.now().isoformat(),
                    "user_id": user_id,
                    "total_memories": len(memories),
                    "provider": "mem0" if self.memory_enabled else "local"
                },
                "memories": memories
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return {
                "success": True,
                "output_path": output_path,
                "total_memories": len(memories)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "output_path": output_path
            }


# 全域記憶系統實例
_global_memory_system = None

def get_mcp_memory_system() -> MCPMemorySystem:
    """獲取全域 MCP 記憶系統實例"""
    global _global_memory_system
    if _global_memory_system is None:
        _global_memory_system = MCPMemorySystem()
    return _global_memory_system


if __name__ == '__main__':
    # 測試記憶系統
    memory_system = MCPMemorySystem()
    
    print("\n🧪 測試記憶系統功能...")
    
    # 測試添加記憶
    print("\n1️⃣ 測試添加記憶...")
    result1 = memory_system.add_memory(
        "這是一個測試記憶，用於驗證 MCP 記憶系統功能",
        metadata={"type": "test", "category": "system_test"}
    )
    print(f"添加結果: {result1}")
    
    # 測試搜尋記憶
    print("\n2️⃣ 測試搜尋記憶...")
    search_results = memory_system.search_memories("測試記憶")
    print(f"搜尋結果: {len(search_results)} 個記憶")
    for result in search_results:
        print(f"  - {result['content'][:50]}...")
    
    # 測試添加 MCP 操作記憶
    print("\n3️⃣ 測試添加 MCP 操作記憶...")
    mcp_result = memory_system.add_mcp_operation_memory(
        "test_operation",
        {"status": "success", "details": "測試操作成功完成"}
    )
    print(f"MCP 操作記憶: {mcp_result}")
    
    # 測試獲取統計
    print("\n4️⃣ 測試記憶統計...")
    stats = memory_system.get_memory_statistics()
    print(f"記憶統計: {stats}")
    
    print("\n✅ 記憶系統測試完成！")