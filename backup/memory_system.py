#!/usr/bin/env python3
"""
MCP 記憶系統 (舊版)
處理 AI agent 的記憶管理
"""

class MemorySystem:
    """記憶系統"""
    
    def __init__(self):
        self.name = "記憶系統"
        print(f"[TOOL] {self.name} 已初始化")
        self.memory_store = {}
    
    def store_memory(self, key, value):
        """儲存記憶"""
        self.memory_store[key] = value
        print(f"[TOOL] 儲存記憶: {key}")
    
    def retrieve_memory(self, key):
        """檢索記憶"""
        value = self.memory_store.get(key, "未找到記憶")
        print(f"[TOOL] 檢索記憶: {key}")
        return value
    
    def list_memories(self):
        """列出所有記憶"""
        return list(self.memory_store.keys())

# 工具實例
memory_system = MemorySystem()