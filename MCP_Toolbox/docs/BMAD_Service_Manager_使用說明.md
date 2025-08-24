# BMAD Service Manager 工具使用說明

## 簡介

`BMADServiceManager` 是一個 MCP 標準工具，用於管理 BMAD API Service 的生命週期。它可以啟動、停止和檢查 BMAD API Service 的狀態。

## 功能

- `start`: 啟動 BMAD API Service。
  - 參數: `dev_mode` (boolean, 選填) - 如果設置為 `true`，則以開發模式啟動服務。
- `stop`: 停止 BMAD API Service。
- `status`: 檢查 BMAD API Service 的狀態。
- `restart`: 重啟 BMAD API Service。
  - 參數: `dev_mode` (boolean, 選填) - 如果設置為 `true`，則以開發模式啟動服務。

## 使用方法

### 通過 MCP CLI 調用

您可以使用 `extend_mcp_cli.py` 腳本來調用這個工具：

```bash
# 檢查狀態
python extend_mcp_cli.py call-tool bmad_service_manager status

# 啟動服務 (正式模式)
python extend_mcp_cli.py call-tool bmad_service_manager start

# 啟動服務 (開發模式)
python extend_mcp_cli.py call-tool bmad_service_manager start --params dev_mode=true

# 停止服務
python extend_mcp_cli.py call-tool bmad_service_manager stop

# 重啟服務 (開發模式)
python extend_mcp_cli.py call-tool bmad_service_manager restart --params dev_mode=true
```

### 通過程式碼調用

您也可以在 Python 程式碼中直接使用這個工具：

```python
from MCP_Toolbox.setup import register_all_tools

# 初始化工具箱
toolbox = register_all_tools()

# 獲取 BMAD Service Manager 工具實例
bmad_manager = toolbox.get_tool("bmad_service_manager")

# 初始化工具
if bmad_manager.initialize():
    # 檢查狀態
    status_result = bmad_manager.execute("status", {})
    print(status_result)
    
    # 啟動服務
    start_result = bmad_manager.execute("start", {"dev_mode": True})
    print(start_result)
    
    # 停止服務
    stop_result = bmad_manager.execute("stop", {})
    print(stop_result)
```

## 注意事項

1. 確保 Node.js 和 npm 已正確安裝並在系統 PATH 中。
2. 確保 `bmad-api-service` 目錄存在且包含 `server.js` 文件。
3. 當服務正在運行時，`stop` 命令可能無法正確停止由其他進程啟動的服務實例。