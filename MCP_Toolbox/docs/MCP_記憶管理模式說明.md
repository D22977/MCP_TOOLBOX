# MCP 記憶管理模式說明

## 📋 概述

MCP (Model Context Protocol) 記憶管理系統是一個智能記憶管理框架，旨在為 AI 系統提供持久化記憶能力，確保對話連續性和知識累積。

## 🏗️ 系統架構

### 1. 記憶提供者 (Memory Providers)

#### 1.1 Mem0 (OpenMemory) - 主要提供者
- **技術基礎**: 基於向量數據庫的智能記憶系統
- **特點**:
  - 語義搜尋能力
  - 自動記憶分類
  - 智能記憶關聯
  - 支援多用戶隔離
- **配置**:
  ```json
  {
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
    }
  }
  ```

#### 1.2 本地記憶存儲 - 備用提供者
- **技術基礎**: JSON 檔案存儲
- **特點**:
  - 無需外部依賴
  - 簡單文本匹配搜尋
  - 本地檔案持久化
- **存儲位置**: `MCP_Toolbox/data/local_memory.json`

### 2. 記憶類型分類

#### 2.1 系統記憶類型
- `user_preference`: 用戶偏好設定
- `ai_commitment`: AI 承諾和約定
- `critical_question`: 關鍵問題記錄
- `technical_fact`: 技術事實和發現
- `system_milestone`: 系統里程碑
- `mcp_operation`: MCP 操作記錄
- `excel_processing`: Excel 處理記錄
- `tool_registration`: 工具註冊記錄
- `task_memory`: 任務記憶
- `task_completion`: 任務完成記錄

#### 2.2 記憶元數據結構
```json
{
  "type": "記憶類型",
  "timestamp": "ISO 時間戳",
  "project": "專案名稱",
  "category": "分類",
  "status": "狀態",
  "metadata": {
    "自定義元數據": "值"
  }
}
```

## 🔧 核心功能

### 3. 記憶操作 API

#### 3.1 基本操作
```python
# 添加記憶
memory.add_memory(content, user_id, metadata)

# 搜尋記憶
results = memory.search_memories(query, user_id, limit)

# 獲取所有記憶
all_memories = memory.get_all_memories(user_id)

# 更新記憶
memory.update_memory(memory_id, new_content)

# 刪除記憶
memory.delete_memory(memory_id)
```

#### 3.2 專業操作
```python
# MCP 操作記憶
memory.add_mcp_operation_memory(operation, result)

# Excel 處理記憶
memory.add_excel_processing_memory(file_path, result)

# 獲取記憶統計
stats = memory.get_memory_statistics()

# 匯出記憶
memory.export_memories(output_path, user_id)
```

### 4. 記憶憲法系統

#### 4.1 憲法規則
1. **規則 2.1**: 強制使用 MCP 工具箱
2. **規則 2.2**: 工具記憶登記制
3. **規則 2.3**: 工具重複檢查
4. **規則 2.4**: 記憶任務清單

#### 4.2 執行機制
- `pre_tool_creation_check`: 工具創建前檢查
- `post_tool_registration`: 工具創建後註冊
- `task_completion_verification`: 任務完成驗證
- `memory_audit_trail`: 記憶審計追蹤

## 🚀 使用流程

### 5. 啟動流程

#### 5.1 統一記憶啟動
```python
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup

# 啟動統一記憶系統
startup_system = unified_memory_startup()

# 檢查現有工具 (憲法規則 2.3)
existing_tools = startup_system.check_existing_tools("工具描述", "類別")

# 註冊新工具 (憲法規則 2.2)
startup_system.register_new_tool(tool_info, project_name)

# 創建任務記憶 (憲法規則 2.4)
task_id = startup_system.create_task_memory("任務描述", project_name)
```

#### 5.2 記憶載入
```bash
# 執行記憶載入腳本
python load_memory.py
```

### 6. 工具管理流程

#### 6.1 工具創建前檢查
1. 搜尋記憶系統中的相關工具記錄
2. 檢查工具註冊表中的現有工具
3. 評估是否需要創建新工具

#### 6.2 工具註冊流程
1. 創建工具資訊結構
2. 添加到專案工具註冊表
3. 記錄到記憶系統
4. 建立專案關聯

#### 6.3 任務記憶管理
1. 創建任務記憶 (狀態: 進行中)
2. 執行任務操作
3. 標記任務完成 (等待人類確認)
4. 人類確認後刪除記憶

## 📊 監控和維護

### 7. 記憶統計

#### 7.1 統計指標
- 總記憶數量
- 記憶類型分布
- 最近記憶記錄
- 系統資訊

#### 7.2 監控工具
```python
# 獲取記憶統計
stats = memory.get_memory_statistics()

# 匯出記憶備份
memory.export_memories("backup.json", user_id)

# 記憶系統健康檢查
health_status = memory.health_check()
```

### 8. 故障恢復

#### 8.1 自動降級
- Mem0 不可用時自動切換到本地存儲
- 保持基本記憶功能運作

#### 8.2 記憶遷移
- 支援從本地存儲遷移到 Mem0
- 保持記憶完整性

## 🔍 最佳實踐

### 9. 記憶管理建議

#### 9.1 記憶內容規範
- 使用清晰的描述性語言
- 包含足夠的上下文資訊
- 添加適當的元數據標籤

#### 9.2 搜尋優化
- 使用關鍵詞進行精確搜尋
- 利用元數據進行過濾
- 設定合適的搜尋限制

#### 9.3 記憶維護
- 定期清理過期記憶
- 合併重複或相似記憶
- 更新過時的技術資訊

## 🚨 注意事項

### 10. 安全和隱私

#### 10.1 數據保護
- 敏感資訊不應存儲在記憶中
- 使用適當的用戶隔離
- 定期備份重要記憶

#### 10.2 系統限制
- 記憶搜尋結果有數量限制
- 本地存儲性能較 Mem0 差
- 需要適當的錯誤處理

## 📈 未來發展

### 11. 計劃功能

#### 11.1 增強功能
- 記憶自動分類優化
- 智能記憶推薦
- 跨專案記憶關聯
- 記憶品質評分

#### 11.2 整合計劃
- 與其他 MCP 工具深度整合
- 支援更多記憶提供者
- 開發記憶分析工具
- 建立記憶共享機制

---

**版本**: 1.0.0  
**更新日期**: 2025-02-08  
**維護者**: MCP 工具箱團隊