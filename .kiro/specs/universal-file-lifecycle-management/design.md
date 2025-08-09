# 通用文件生命週期管理系統 - 設計文檔

## 概述

設計一個高度可配置、可重用的文件生命週期管理系統，支援按日期分類的temp存放、靈活的自動刪除週期，以及完整的資料庫架構，可以輕鬆部署到不同專案中。

## 架構

### 核心組件

```mermaid
graph TB
    A[配置管理器] --> B[文件分類器]
    B --> C[生命週期管理器]
    C --> D[Temp存放管理器]
    D --> E[自動清理引擎]
    E --> F[審計記錄器]
    F --> G[恢復管理器]
    
    H[資料庫層] --> I[文件註冊表]
    H --> J[生命週期策略表]
    H --> K[Temp存放記錄表]
    H --> L[審計日誌表]
    
    M[API層] --> N[RESTful API]
    M --> O[配置API]
    M --> P[監控API]
```

## 組件和接口

### 1. 配置管理器 (ConfigurationManager)

**職責**: 管理跨專案的配置參數和環境設定

**核心接口**:
```python
class ConfigurationManager:
    def load_project_config(self, project_id: str) -> ProjectConfig
    def get_lifecycle_policy(self, file_type: str) -> LifecyclePolicy
    def update_cleanup_schedule(self, policy_id: str, schedule: Schedule)
    def validate_configuration(self, config: dict) -> ValidationResult
```

**配置KEY設計**:
```yaml
project:
  id: "mcp-enforcement-system"
  name: "MCP強制執行系統"
  version: "1.0.0"
  
file_types:
  temp_files:
    pattern: "temp_*"
    temp_storage_days: 3
    auto_delete_days: 7
    require_approval: false
    
  test_files:
    pattern: "test_*,*_test.py"
    temp_storage_days: 7
    auto_delete_days: 14
    require_approval: true
    
  mcp_tasks:
    pattern: "mcp_task_*"
    temp_storage_days: 7
    auto_delete_days: 30
    require_approval: false

storage:
  temp_directory: ".temp_storage"
  archive_directory: ".archive"
  date_format: "YYYY-MM-DD"
  max_temp_size_mb: 1000
```

### 2. 文件分類器 (FileClassifier)

**職責**: 根據文件名模式和內容分析確定文件類型

**核心接口**:
```python
class FileClassifier:
    def classify_file(self, file_path: str) -> FileType
    def match_pattern(self, filename: str, patterns: List[str]) -> bool
    def analyze_file_content(self, file_path: str) -> ContentAnalysis
    def get_file_importance_score(self, file_path: str) -> float
```

### 3. 生命週期管理器 (LifecycleManager)

**職責**: 管理文件的整個生命週期，從創建到最終刪除

**核心接口**:
```python
class LifecycleManager:
    def register_file(self, file_path: str) -> FileRecord
    def update_file_status(self, file_id: str, status: FileStatus)
    def check_cleanup_candidates(self) -> List[FileRecord]
    def execute_lifecycle_transition(self, file_id: str, transition: Transition)
```

### 4. Temp存放管理器 (TempStorageManager)

**職責**: 管理按日期分類的temp存放機制

**核心接口**:
```python
class TempStorageManager:
    def move_to_temp_storage(self, file_path: str, reason: str) -> TempRecord
    def create_date_directory(self, date: datetime) -> str
    def list_temp_files_by_date(self, start_date: datetime, end_date: datetime) -> List[TempRecord]
    def restore_from_temp(self, temp_record_id: str) -> bool
```

**目錄結構設計**:
```
.temp_storage/
├── 2025-01-30/
│   ├── 143052_temp_analysis.py
│   ├── 143127_test_runner.py
│   └── metadata.json
├── 2025-01-29/
│   ├── 091234_mcp_task_abc123.py
│   └── metadata.json
└── archived/
    └── 2025-01-28.tar.gz
```

### 5. 自動清理引擎 (AutoCleanupEngine)

**職責**: 執行自動化的文件清理任務

**核心接口**:
```python
class AutoCleanupEngine:
    def schedule_cleanup_tasks(self) -> List[CleanupTask]
    def execute_cleanup_task(self, task: CleanupTask) -> CleanupResult
    def check_approval_requirements(self, file_record: FileRecord) -> bool
    def generate_cleanup_report(self) -> CleanupReport
```

## 資料模型

### 核心資料表設計

#### 1. 專案配置表 (project_configurations)
```sql
CREATE TABLE project_configurations (
    id TEXT PRIMARY KEY,
    project_id TEXT UNIQUE NOT NULL,
    project_name TEXT NOT NULL,
    project_version TEXT NOT NULL,
    config_data TEXT NOT NULL,  -- JSON配置
    environment TEXT DEFAULT 'production',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    is_active BOOLEAN DEFAULT 1
);
```

#### 2. 文件生命週期策略表 (lifecycle_policies)
```sql
CREATE TABLE lifecycle_policies (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    policy_name TEXT NOT NULL,
    file_type_pattern TEXT NOT NULL,
    temp_storage_hours INTEGER NOT NULL,
    auto_delete_hours INTEGER NOT NULL,
    require_manual_approval BOOLEAN DEFAULT 0,
    importance_threshold FLOAT DEFAULT 0.5,
    policy_config TEXT DEFAULT '{}',  -- JSON額外配置
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    is_active BOOLEAN DEFAULT 1,
    FOREIGN KEY (project_id) REFERENCES project_configurations (project_id)
);
```

#### 3. 文件註冊表 (file_registry)
```sql
CREATE TABLE file_registry (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    file_path TEXT NOT NULL,
    original_path TEXT,
    file_name TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    file_hash TEXT NOT NULL,
    lifecycle_stage TEXT DEFAULT 'active',  -- active, temp_storage, archived, deleted
    importance_score FLOAT DEFAULT 0.5,
    last_accessed_at TEXT,
    access_count INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    metadata TEXT DEFAULT '{}',  -- JSON元數據
    FOREIGN KEY (project_id) REFERENCES project_configurations (project_id)
);
```

#### 4. Temp存放記錄表 (temp_storage_records)
```sql
CREATE TABLE temp_storage_records (
    id TEXT PRIMARY KEY,
    file_registry_id TEXT NOT NULL,
    original_path TEXT NOT NULL,
    temp_storage_path TEXT NOT NULL,
    temp_date TEXT NOT NULL,  -- YYYY-MM-DD格式
    moved_reason TEXT NOT NULL,
    scheduled_deletion_at TEXT,
    can_restore BOOLEAN DEFAULT 1,
    restore_deadline TEXT,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (file_registry_id) REFERENCES file_registry (id)
);
```

#### 5. 生命週期事件表 (lifecycle_events)
```sql
CREATE TABLE lifecycle_events (
    id TEXT PRIMARY KEY,
    file_registry_id TEXT NOT NULL,
    event_type TEXT NOT NULL,  -- created, accessed, moved_to_temp, restored, deleted
    event_timestamp TEXT NOT NULL,
    event_reason TEXT,
    event_details TEXT DEFAULT '{}',  -- JSON事件詳情
    triggered_by TEXT,  -- system, user, scheduler
    success BOOLEAN DEFAULT 1,
    error_message TEXT,
    FOREIGN KEY (file_registry_id) REFERENCES file_registry (id)
);
```

#### 6. 清理任務表 (cleanup_tasks)
```sql
CREATE TABLE cleanup_tasks (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    task_type TEXT NOT NULL,  -- scheduled, manual, emergency
    target_files TEXT NOT NULL,  -- JSON文件ID列表
    scheduled_at TEXT NOT NULL,
    executed_at TEXT,
    task_status TEXT DEFAULT 'pending',  -- pending, running, completed, failed
    approval_required BOOLEAN DEFAULT 0,
    approved_by TEXT,
    approved_at TEXT,
    task_result TEXT DEFAULT '{}',  -- JSON結果
    created_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES project_configurations (project_id)
);
```

### 索引設計

```sql
-- 性能優化索引
CREATE INDEX idx_file_registry_project_type ON file_registry (project_id, file_type);
CREATE INDEX idx_file_registry_lifecycle_stage ON file_registry (lifecycle_stage);
CREATE INDEX idx_file_registry_last_accessed ON file_registry (last_accessed_at);
CREATE INDEX idx_temp_storage_temp_date ON temp_storage_records (temp_date);
CREATE INDEX idx_temp_storage_scheduled_deletion ON temp_storage_records (scheduled_deletion_at);
CREATE INDEX idx_lifecycle_events_timestamp ON lifecycle_events (event_timestamp);
CREATE INDEX idx_cleanup_tasks_scheduled ON cleanup_tasks (scheduled_at, task_status);
```

## 錯誤處理

### 錯誤分類和處理策略

1. **配置錯誤**
   - 無效的配置參數 → 使用默認值並記錄警告
   - 缺失的配置文件 → 創建默認配置

2. **文件操作錯誤**
   - 文件不存在 → 更新資料庫狀態，記錄事件
   - 權限不足 → 記錄錯誤，跳過操作

3. **存儲空間錯誤**
   - Temp存放空間不足 → 觸發緊急清理模式
   - 資料庫空間不足 → 壓縮舊記錄，歸檔日誌

4. **並發操作錯誤**
   - 文件鎖定衝突 → 重試機制，最大重試3次
   - 資料庫鎖定 → 使用事務隔離，避免死鎖

## 測試策略

### 單元測試
- 配置管理器的配置加載和驗證
- 文件分類器的模式匹配和內容分析
- 生命週期管理器的狀態轉換
- Temp存放管理器的目錄創建和文件移動

### 集成測試
- 完整的文件生命週期流程
- 跨組件的數據一致性
- 多專案環境下的隔離性
- 自動清理任務的端到端執行

### 性能測試
- 大量文件的批處理性能
- 資料庫查詢優化效果
- 並發操作的穩定性
- 長期運行的記憶體使用

### 兼容性測試
- 不同作業系統的文件路徑處理
- 各種文件類型的正確識別
- 資料庫遷移的向後兼容性
- 配置格式的版本兼容性

## 部署和維護

### 部署步驟
1. 安裝依賴包和資料庫
2. 創建專案配置文件
3. 初始化資料庫架構
4. 配置清理任務調度器
5. 啟動監控和日誌服務

### 維護任務
- 定期備份資料庫和配置
- 監控存儲空間使用情況
- 更新文件分類規則
- 優化資料庫性能
- 審查和更新清理策略

### 監控指標
- 文件處理吞吐量
- Temp存放空間使用率
- 自動清理成功率
- 系統錯誤頻率
- 用戶恢復請求數量