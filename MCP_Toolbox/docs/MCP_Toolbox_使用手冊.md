# MCP Toolbox 使用手冊

## 📋 簡介

MCP Toolbox 是一個通用的 Model Context Protocol (MCP) 工具集合，提供跨專案的基礎設施和支援工具。它為 AI 系統提供持久化記憶能力，確保對話連續性和知識累積。

## 🚀 快速開始

### 安裝與設置

```bash
# 安裝依賴
pip install -r requirements.txt

# 測試工具箱
python test_toolbox.py
```

### 基本使用

#### 記憶管理系統
```python
from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system

# 獲取記憶系統實例
memory = get_mcp_memory_system()

# 添加記憶
memory.add_memory("重要資訊", metadata={'type': 'user_preference'})

# 搜尋記憶
results = memory.search_memories("重要資訊")
```

#### 統一啟動系統
```python
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup

# 啟動統一記憶系統
startup_system = unified_memory_startup()

# 檢查現有工具
existing_tools = startup_system.check_existing_tools("工具描述", "類別")

# 註冊新工具
tool_info = {
    "name": "示範工具",
    "description": "這是一個示範工具",
    "path": "demo/demo_tool.py",
    "category": "demo"
}
startup_system.register_new_tool(tool_info, "demo_project")
```

#### Excel 專案支援工具
```python
# Excel 驗證管理
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager
validator = ExcelValidationManager()

# 範本檢測
from MCP_Toolbox.tools.template_detector import TemplateDetector
detector = TemplateDetector()

# 真實資料分析
from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
analyzer = RealDataAnalyzer()
```

## 🔧 核心功能詳解

### 1. 記憶管理系統

記憶管理系統提供智能記憶功能，支援多種記憶類型和操作。

#### 支援的記憶類型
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

#### 主要 API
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

# MCP 操作記憶
memory.add_mcp_operation_memory(operation, result)

# Excel 處理記憶
memory.add_excel_processing_memory(file_path, result)

# 獲取記憶統計
stats = memory.get_memory_statistics()

# 匯出記憶
memory.export_memories(output_path, user_id)
```

### 2. 統一啟動系統

統一啟動系統整合所有記憶相關功能，提供統一的啟動介面。

#### 主要功能
- 初始化記憶系統
- 載入記憶憲法
- 載入專案工具註冊表
- 工具重複檢查
- 工具註冊管理
- 任務記憶管理

#### 主要 API
```python
# 檢查現有工具 (憲法規則 2.3)
startup_system.check_existing_tools("工具描述", "類別")

# 註冊新工具 (憲法規則 2.2)
startup_system.register_new_tool(tool_info, project_name)

# 創建任務記憶 (憲法規則 2.4)
task_id = startup_system.create_task_memory("任務描述", project_name)

# 完成任務記憶
startup_system.complete_task_memory(task_id, "完成說明")
```

### 3. 工具箱管理器

工具箱管理器統一管理所有 MCP 工具，強制其他 AI 使用 MCP 工具。

#### 主要功能
- 工具註冊與發現
- 工具載入與實例化
- 合規檢查與強制執行
- 使用日誌與報告

#### 主要 API
```python
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

# 初始化管理器
toolbox = MCPToolboxManager()

# 列出可用工具
tools = toolbox.list_available_tools()

# 載入工具實例
tool_instance = toolbox.load_tool_instance('tool_id')

# 驗證 AI 合規性
compliance_report = toolbox.validate_ai_compliance(ai_operations)

# 生成使用報告
report = toolbox.generate_usage_report()
```

### 4. 檔案生命週期管理器

檔案生命週期管理器提供智能檔案組織和專案結構管理。

#### 主要功能
- 檔案用途分析
- 檔案位置建議
- 檔案組織與移動
- 專案結構創建
- 錯置檔案掃描

#### 主要 API
```python
from MCP_Toolbox.systems.mcp_file_lifecycle_manager import MCPFileLifecycleManager

# 初始化管理器
file_manager = MCPFileLifecycleManager()

# 分析檔案用途
analysis = file_manager.analyze_file_purpose("filename.py")

# 組織檔案
result = file_manager.organize_file("current_path.py", "target_project", "target_purpose")

# 創建專案結構
file_manager.create_project_structure("project_name")

# 掃描錯置檔案
misplaced_files = file_manager.scan_misplaced_files()
```

## 🛠️ 工具詳解

### 通用工具

#### organize_data_files.py
- **功能**: 整理和組織資料檔案
- **用途**: 檔案系統管理和清理
- **服務對象**: 所有專案

#### create_realistic_test_files.py
- **功能**: 生成真實測試檔案
- **用途**: 測試資料準備
- **服務對象**: 測試和開發

#### working_mcp_server.py
- **功能**: MCP 伺服器工具
- **用途**: MCP 協議測試和開發
- **服務對象**: MCP 相關專案

### Excel 專案支援工具

#### excel_validation_manager.py
- **功能**: Excel 驗證管理
- **專門服務**: excel_report_converter
- **主要特性**:
  - 完整驗證流程管理
  - 品質分數計算
  - 異常檢測和報告
  - 批次驗證支援

#### real_data_analyzer.py
- **功能**: 真實資料分析器
- **專門服務**: excel_report_converter
- **主要特性**:
  - 營造報表格式分析
  - 統計差異檢測
  - 快照品質評估
  - 資料完整性檢查

#### real_file_validator.py
- **功能**: 真實檔案驗證器
- **專門服務**: excel_report_converter
- **主要特性**:
  - 真實營造報表驗證
  - 資料到資料庫驗證流程
  - 檔案完整性檢查
  - 轉換結果驗證

#### template_detector.py
- **功能**: 範本檢測器
- **專門服務**: excel_report_converter
- **主要特性**:
  - 範本與快照模式區分
  - 檔案結構雜湊計算
  - 相似檔案群組識別
  - 範本代表檔案選擇

#### snapshot_analyzer.py
- **功能**: 快照分析器
- **專門服務**: excel_report_converter
- **主要特性**:
  - 深度快照分析
  - 品質問題診斷
  - 快照統計報告
  - 異常模式識別

## 📊 記憶憲法規則

### 規則 2.1: 強制使用 MCP 工具箱
- 開發過程中必須使用 MCP 工具箱
- 系統自動檢查和執行

### 規則 2.2: 工具記憶登記制
- 創建的工具必須登記在記憶中
- 以專案方式進行關聯式記憶
- 詳細記錄工具資訊和元數據

### 規則 2.3: 工具重複檢查
- 創建工具前先搜尋現有工具
- 避免重複開發
- 提供現有工具建議

### 規則 2.4: 記憶任務清單
- 記憶系統等於 task.md list
- 完成後與人類確認後刪除
- 任務狀態追蹤和生命週期管理

## 🔌 API 詳解

### 記憶管理 API

#### 基本操作
```python
# 添加記憶
memory.add_memory(content, user_id="mcp_system", metadata=None)

# 搜尋記憶
results = memory.search_memories(query, user_id="mcp_system", limit=10)

# 獲取所有記憶
all_memories = memory.get_all_memories(user_id="mcp_system")

# 更新記憶
memory.update_memory(memory_id, new_content)

# 刪除記憶
memory.delete_memory(memory_id)
```

#### 專業操作
```python
# MCP 操作記憶
memory.add_mcp_operation_memory(operation, result, user_id="mcp_system")

# Excel 處理記憶
memory.add_excel_processing_memory(file_path, processing_result, user_id="excel_processor")

# 獲取記憶統計
stats = memory.get_memory_statistics()

# 匯出記憶
export_result = memory.export_memories(output_path, user_id="mcp_system")
```

### 工具管理 API

#### 工具檢查和註冊
```python
# 檢查現有工具
existing_tools = startup_system.check_existing_tools("工具描述", "類別")

# 註冊新工具
registration_result = startup_system.register_new_tool(tool_info, project_name)
```

#### 任務記憶管理
```python
# 創建任務記憶
task_id = startup_system.create_task_memory("任務描述", project_name)

# 完成任務記憶
completion_result = startup_system.complete_task_memory(task_id, "完成說明")
```

## 🚀 服務管理

### 主啟動器 (launch_portable_mcp_suite.py)

主啟動器是管理所有註冊服務的統一入口點。

#### 使用方法
```bash
# 列出所有可用服務
python launch_portable_mcp_suite.py list

# 啟動特定服務
python launch_portable_mcp_suite.py start tool_id
```

### 工具搜尋 API 服務

工具搜尋 API 服務提供關鍵字搜尋和智能語意搜尋功能。

#### API 端點
- `/search?q=關鍵字` - 關鍵字搜尋
- `/intelligent-search?q=查詢` - 智能語意搜尋
- `/tools/count` - 工具計數

#### 使用方法
```bash
# 啟動服務
python launch_portable_mcp_suite.py start tool_21

# 使用 API
curl "http://localhost:8000/search?q=server"
```

## 🧪 測試與驗證

### 執行完整測試
```bash
python test_toolbox.py
```

### 測試項目
1. MCP Toolbox 初始化
2. 記憶系統
3. 檔案生命週期管理器
4. OXYGENT 整合系統
5. 工具註冊表

### 測試報告
測試完成後會生成詳細報告，包含：
- 測試項目統計
- 通過/失敗數量
- 詳細測試結果
- 系統狀態摘要

## 📈 最佳實踐

### 記憶管理最佳實踐
1. 使用清晰的描述性語言記錄記憶
2. 包含足夠的上下文資訊
3. 添加適當的元數據標籤
4. 定期清理過期記憶
5. 合併重複或相似記憶

### 工具開發最佳實踐
1. 新工具需註冊到 MCPToolboxManager
2. 必須提供 docstring、使用範例與測試
3. 更新 docs/ 與 data/project_tools_registry.json
4. 遵循記憶憲法規則
5. 提供完整的錯誤處理

### 安全與隱私
1. 敏感資訊不應存儲在記憶中
2. 使用適當的用戶隔離機制
3. 定期備份重要記憶
4. 注意記憶搜尋結果數量限制
5. 適當處理錯誤和降級機制

## 🤝 整合指南

### 與 excel_report_converter 整合
```python
# 在 excel_report_converter 中使用
sys.path.append('MCP_Toolbox')
from MCP_Toolbox.tools.excel_validation_manager import ExcelValidationManager

validator = ExcelValidationManager()
```

### 與其他 MCP 專案整合
```python
# 導入 MCP 工具箱
sys.path.append('MCP_Toolbox')
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup

# 初始化系統
startup_system = unified_memory_startup()
```

## 📄 附錄

### 配置文件
- `config/toolbox_config.json` - 主要工具箱配置
- `config/memory_constitution.json` - 記憶憲法規則
- `data/project_tools_registry.json` - 專案工具註冊表

### 重要目錄
- `core/` - 核心系統組件
- `systems/` - 系統服務組件
- `tools/` - 工具集合
- `docs/` - 文件目錄
- `services/` - 服務目錄

---
**版本**: 1.0.0  
**更新日期**: 2025-08-18  
**維護者**: MCP 工具箱團隊