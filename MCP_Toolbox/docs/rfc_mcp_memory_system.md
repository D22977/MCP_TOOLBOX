# RFC: MCP 記憶系統 API 與數據模型

## 1. 概述

**標題**: RFC: MCP 記憶系統 API 與數據模型
**作者**: [您的姓名]
**狀態**: 草等 (Draft)
**創建日期**: 2025-08-20
**相關組件**: `tools/mcp_memory_system.py`

### 1.1 目的

本文檔定義了 `MCPMemorySystem` 的核心 API 接口、數據模型和行為規範。其目的是為記憶的儲存、檢索、管理和未來的語義搜尋提供一個清晰、一致且可擴展的基礎。

### 1.2 背景與動機

記憶是 MCP 生態系統的核心，它使 AI Agent 能夠跨會話、跨任務保持上下文和學習。一個設計良好的記憶系統對於構建智能、連貫的 AI 應用至關重要。`MCPMemorySystem` 旨在提供一個強大而靈活的記憶管理解決方案。

## 2. 數據模型

### 2.1 記憶條目 (Memory Entry)

記憶系統中的基本單位是一個記憶條目。

```json
{
  "id": "INTEGER (Primary Key, Auto-increment)",
  "category": "TEXT (NOT NULL) - 記憶的分類 (如 'project', 'user', 'conversation')",
  "key": "TEXT (NOT NULL) - 記憶的唯一鍵 (在分類內唯一)",
  "value": "TEXT (NOT NULL) - 記憶的值 (JSON 序列化)",
  "metadata": "TEXT - 元數據 (JSON 序列化, 可包含 importance, tags, source 等)",
  "created_at": "TIMESTAMP (DEFAULT CURRENT_TIMESTAMP) - 創建時間",
  "updated_at": "TIMESTAMP (DEFAULT CURRENT_TIMESTAMP) - 更新時間"
}
```

### 2.2 元數據 (Metadata) 示例

```json
{
  "importance": 8, // 重要性 (1-10)
  "tags": ["api_key", "credential"], // 標籤
  "source": "user_input", // 來源
  "embedding": "[0.12, -0.45, ...]" // (未來) 向量嵌入
}
```

## 3. 核心 API 規範

### 3.1 `MCPMemorySystem` 類

位於 `tools/mcp_memory_system.py`。

#### 3.1.1 初始化

```python
class MCPMemorySystem:
    def __init__(self, db_path: str = "mcp_memory.db"):
        """
        初始化記憶系統。
        
        參數:
            db_path (str): SQLite 資料庫檔案路徑。預設為 "mcp_memory.db"。
        """
        pass
```

#### 3.1.2 儲存記憶

```python
    def store_memory(self, category: str, key: str, value: Any, metadata: Optional[Dict] = None) -> bool:
        """
        儲存或更新一個記憶條目。
        
        參數:
            category (str): 記憶分類。
            key (str): 記憶鍵 (在分類內唯一)。
            value (Any): 記憶值 (將被序列化為 JSON)。
            metadata (dict, optional): 元數據。預設為 None。
            
        返回:
            bool: 儲存成功返回 True，否則返回 False。
        """
        pass
```

#### 3.1.3 檢索記憶

```python
    def retrieve_memory(self, category: str, key: str) -> Any:
        """
        根據分類和鍵檢索記憶值。
        
        參數:
            category (str): 記憶分類。
            key (str): 記憶鍵。
            
        返回:
            Any: 記憶值。如果未找到則返回 None。
        """
        pass
```

#### 3.1.4 搜尋記憶

```python
    def search_memories(self, query: str, category: Optional[str] = None, min_importance: int = 1) -> List[Dict]:
        """
        搜尋記憶條目。
        
        參數:
            query (str): 搜尋查詢 (匹配鍵或分類)。
            category (str, optional): 限定搜尋的分類。預設為 None (搜尋所有分類)。
            min_importance (int): 最低重要性 (1-10)。預設為 1。
            
        返回:
            List[Dict]: 符合條件的記憶條目列表 (包含所有字段)。
        """
        pass
```

#### 3.1.5 列出記憶

```python
    def list_memories(self, category: Optional[str] = None) -> List[Dict]:
        """
        列出記憶條目 (不包含 value，僅元數據)。
        
        參數:
            category (str, optional): 限定列出的分類。預設為 None (列出所有分類)。
            
        返回:
            List[Dict]: 記憶條目列表 (不包含 value)。
        """
        pass
```

#### 3.1.6 刪除記憶

```python
    def delete_memory(self, category: str, key: str) -> bool:
        """
        刪除一個記憶條目。
        
        參數:
            category (str): 記憶分類。
            key (str): 記憶鍵。
            
        返回:
            bool: 刪除成功返回 True，否則返回 False。
        """
        pass
```

## 4. 行為規範

- **初始化**: 創建或連接到 SQLite 資料庫，並確保記憶表結構存在。
- **序列化**: `value` 和 `metadata` 在存儲前必須序列化為 JSON 字串，在檢索後反序列化。
- **時間戳**: `updated_at` 應在每次更新記憶時自動刷新。
- **搜尋**: `search_memories` 應支援對 `key`, `category` 的模糊搜尋，並能根據 `metadata` 中的 `importance` 篩選。
- **錯誤處理**: 所有方法都應妥善處理資料庫操作異常，並返回明確的錯誤信息或狀態碼。

## 5. 未來發展方向

- **語義搜尋**: 整合向量嵌入和向量資料庫，實現基於語意的記憶搜尋。
- **記憶過期**: 為記憶條目添加 TTL (Time-To-Live) 機制。
- **記憶壓縮**: 實現自動化的記憶摘要和壓縮功能。
- **權限控制**: 為不同的記憶分類或條目設置訪問權限。