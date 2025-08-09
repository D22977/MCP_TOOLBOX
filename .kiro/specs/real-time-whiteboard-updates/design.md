# 實時白板更新系統設計文檔

## 概述

本設計文檔描述了如何實現一個實時白板更新系統，解決當前執行指令後畫面不會自動更新的問題。系統將提供即時的狀態反饋、自動刷新機制和優化的用戶體驗。

## 架構

### 系統架構圖

```mermaid
graph TB
    A[用戶界面] --> B[實時更新控制器]
    B --> C[資料庫監聽器]
    B --> D[狀態管理器]
    B --> E[更新調度器]
    
    C --> F[SQLite資料庫]
    D --> G[緩存層]
    E --> H[WebSocket服務器]
    
    F --> I[任務表]
    F --> J[角色表]
    F --> K[記憶表]
    
    H --> L[瀏覽器客戶端]
    H --> M[終端界面]
    
    subgraph "更新機制"
        N[輪詢更新]
        O[事件驅動更新]
        P[增量更新]
    end
    
    B --> N
    B --> O
    B --> P
```

### 核心組件

#### 1. 實時更新控制器 (RealTimeUpdateController)
- 協調所有更新活動
- 管理更新頻率和策略
- 處理用戶請求和系統事件

#### 2. 資料庫監聽器 (DatabaseListener)
- 監控SQLite資料庫變化
- 檢測任務、角色、記憶的增刪改
- 觸發相應的更新事件

#### 3. 狀態管理器 (StateManager)
- 維護當前系統狀態快照
- 比較狀態變化
- 生成增量更新數據

#### 4. 更新調度器 (UpdateScheduler)
- 管理更新時機和頻率
- 實現智能調度算法
- 處理並發更新請求

## 組件和接口

### 核心類設計

```python
class RealTimeUpdateController:
    def __init__(self):
        self.db_listener = DatabaseListener()
        self.state_manager = StateManager()
        self.update_scheduler = UpdateScheduler()
        self.websocket_server = WebSocketServer()
    
    def start_monitoring(self):
        """開始實時監控"""
        pass
    
    def handle_database_change(self, change_event):
        """處理資料庫變化事件"""
        pass
    
    def broadcast_update(self, update_data):
        """廣播更新到所有客戶端"""
        pass

class DatabaseListener:
    def __init__(self, db_path):
        self.db_path = db_path
        self.last_check_time = None
        self.change_callbacks = []
    
    def start_listening(self):
        """開始監聽資料庫變化"""
        pass
    
    def check_for_changes(self):
        """檢查資料庫變化"""
        pass
    
    def register_callback(self, callback):
        """註冊變化回調函數"""
        pass

class StateManager:
    def __init__(self):
        self.current_state = {}
        self.previous_state = {}
    
    def update_state(self, new_data):
        """更新狀態"""
        pass
    
    def get_changes(self):
        """獲取狀態變化"""
        pass
    
    def create_snapshot(self):
        """創建狀態快照"""
        pass

class UpdateScheduler:
    def __init__(self):
        self.update_frequency = 3  # 秒
        self.is_active = False
        self.pending_updates = []
    
    def schedule_update(self, update_type, data):
        """調度更新"""
        pass
    
    def adjust_frequency(self, activity_level):
        """調整更新頻率"""
        pass
    
    def process_pending_updates(self):
        """處理待處理的更新"""
        pass
```

### API接口設計

```python
# REST API 端點
GET /api/whiteboard/status          # 獲取當前白板狀態
GET /api/whiteboard/updates         # 獲取最新更新
POST /api/whiteboard/refresh        # 手動刷新
GET /api/whiteboard/history         # 獲取變化歷史

# WebSocket 事件
{
    "type": "task_update",
    "data": {
        "task_id": "uuid",
        "old_status": "pending",
        "new_status": "assigned",
        "assigned_role": "MCP驗證專家",
        "timestamp": "2025-07-31T10:00:00"
    }
}

{
    "type": "role_update",
    "data": {
        "role_id": "uuid",
        "name": "MCP驗證專家",
        "workload_change": +1,
        "new_workload": "2/3"
    }
}

{
    "type": "system_stats",
    "data": {
        "total_tasks": 102,
        "completed_tasks": 72,
        "pending_tasks": 30,
        "active_roles": 15,
        "memory_count": 254
    }
}
```

## 數據模型

### 更新事件模型

```python
@dataclass
class UpdateEvent:
    event_id: str
    event_type: str  # 'task_update', 'role_update', 'system_stats'
    timestamp: datetime
    data: Dict[str, Any]
    priority: int  # 1-10, 10最高
    
@dataclass
class TaskUpdateEvent(UpdateEvent):
    task_id: str
    old_status: str
    new_status: str
    assigned_role: Optional[str]
    
@dataclass
class RoleUpdateEvent(UpdateEvent):
    role_id: str
    role_name: str
    workload_change: int
    performance_metrics: Dict[str, float]
```

### 狀態快照模型

```python
@dataclass
class SystemSnapshot:
    timestamp: datetime
    tasks: List[Dict]
    roles: List[Dict]
    system_stats: Dict[str, int]
    memory_count: int
    
    def compare_with(self, other_snapshot) -> List[UpdateEvent]:
        """比較兩個快照並生成更新事件"""
        pass
```

## 錯誤處理

### 錯誤類型和處理策略

```python
class UpdateSystemError(Exception):
    """更新系統基礎異常"""
    pass

class DatabaseConnectionError(UpdateSystemError):
    """資料庫連接錯誤"""
    def handle(self):
        # 嘗試重新連接
        # 降級到離線模式
        # 通知用戶
        pass

class UpdateFrequencyError(UpdateSystemError):
    """更新頻率過高錯誤"""
    def handle(self):
        # 自動調整頻率
        # 合併更新請求
        # 記錄性能指標
        pass

class StateInconsistencyError(UpdateSystemError):
    """狀態不一致錯誤"""
    def handle(self):
        # 執行完整同步
        # 重建狀態快照
        # 通知管理員
        pass
```

### 錯誤恢復機制

1. **自動重試**: 網絡錯誤自動重試3次
2. **降級服務**: 關鍵錯誤時提供基本功能
3. **狀態修復**: 檢測到不一致時自動修復
4. **用戶通知**: 友好的錯誤訊息和解決建議

## 測試策略

### 單元測試

```python
class TestRealTimeUpdateController:
    def test_database_change_detection(self):
        """測試資料庫變化檢測"""
        pass
    
    def test_update_frequency_adjustment(self):
        """測試更新頻率調整"""
        pass
    
    def test_concurrent_updates(self):
        """測試並發更新處理"""
        pass

class TestDatabaseListener:
    def test_change_detection_accuracy(self):
        """測試變化檢測準確性"""
        pass
    
    def test_performance_under_load(self):
        """測試高負載下的性能"""
        pass
```

### 集成測試

```python
class TestRealTimeIntegration:
    def test_end_to_end_update_flow(self):
        """測試端到端更新流程"""
        # 1. 執行任務操作
        # 2. 檢測資料庫變化
        # 3. 生成更新事件
        # 4. 廣播到客戶端
        # 5. 驗證界面更新
        pass
    
    def test_multi_user_synchronization(self):
        """測試多用戶同步"""
        pass
    
    def test_error_recovery(self):
        """測試錯誤恢復"""
        pass
```

### 性能測試

```python
class TestPerformance:
    def test_update_latency(self):
        """測試更新延遲 - 目標 < 100ms"""
        pass
    
    def test_concurrent_users(self):
        """測試並發用戶 - 目標支援10個用戶"""
        pass
    
    def test_memory_usage(self):
        """測試記憶體使用 - 目標 < 50MB"""
        pass
```

## 部署和配置

### 配置文件

```yaml
# real_time_config.yaml
real_time_update:
  enabled: true
  default_frequency: 3  # 秒
  max_frequency: 1      # 最高頻率
  min_frequency: 10     # 最低頻率
  
database_monitoring:
  check_interval: 1     # 秒
  batch_size: 100       # 批次大小
  timeout: 5            # 超時時間
  
websocket:
  port: 8765
  max_connections: 50
  heartbeat_interval: 30
  
performance:
  max_pending_updates: 1000
  update_merge_window: 500  # 毫秒
  cache_size: 10000
  
logging:
  level: INFO
  file: "real_time_updates.log"
  max_size: "10MB"
  backup_count: 5
```

### 啟動腳本

```python
# start_real_time_system.py
def main():
    # 載入配置
    config = load_config('real_time_config.yaml')
    
    # 初始化組件
    controller = RealTimeUpdateController(config)
    
    # 啟動服務
    controller.start_monitoring()
    
    print("🚀 實時白板更新系統已啟動")
    print(f"📊 監控頻率: {config['default_frequency']}秒")
    print(f"🌐 WebSocket端口: {config['websocket']['port']}")
    
    # 保持運行
    try:
        controller.run_forever()
    except KeyboardInterrupt:
        print("⏹️ 正在關閉實時更新系統...")
        controller.shutdown()

if __name__ == "__main__":
    main()
```

## 監控和指標

### 關鍵指標

1. **更新延遲**: 從資料庫變化到界面更新的時間
2. **更新成功率**: 成功更新的百分比
3. **系統負載**: CPU和記憶體使用率
4. **用戶活躍度**: 連接用戶數和操作頻率
5. **錯誤率**: 各類錯誤的發生頻率

### 監控儀表板

```python
class MonitoringDashboard:
    def get_metrics(self):
        return {
            "update_latency_avg": "45ms",
            "update_success_rate": "99.2%",
            "active_connections": 3,
            "pending_updates": 12,
            "error_rate": "0.1%",
            "system_health": "excellent"
        }
    
    def generate_report(self):
        """生成性能報告"""
        pass
```

這個設計提供了完整的實時更新解決方案，將徹底解決執行指令後畫面不更新的問題，並提供優秀的用戶體驗。