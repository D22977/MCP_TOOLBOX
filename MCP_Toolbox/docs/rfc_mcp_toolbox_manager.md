# RFC: MCP Toolbox Manager API 與行為規範

## 1. 概述

**標題**: RFC: MCP Toolbox Manager API 與行為規範
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-20
**相關組件**: MCP Toolbox Core

### 1.1 目的

本文檔定義了 `MCPToolboxManager` 的核心 API 接口和行為規範。其目的是為工具開發者和系統整合者提供清晰、一致的規範，確保工具箱管理的標準化和可靠性。

### 1.2 背景與動機

`MCPToolboxManager` 是 MCP Toolbox 的核心管理器，負責工具的註冊、發現和生命週期管理。為了確保其穩定性和可擴展性，需要定義一套清晰的接口和規範。

## 2. 核心組件 API 規範

### 2.1 `MCPToolboxManager` (位於 `core/__init__.py`)

這是 MCP Toolbox 的核心管理器，負責工具的註冊、發現和生命週期管理。

#### 2.1.1 API 定義

```python
class MCPToolboxManager:
    def __init__(self):
        """初始化工具箱管理器。"""
        pass

    def register_tool(self, tool_id: str, tool_instance: object) -> bool:
        """
        註冊一個工具實例。

        參數:
            tool_id (str): 工具的唯一識別符。
            tool_instance (object): 工具的實例對象。建議實現標準工具接口。

        返回:
            bool: 註冊成功返回 True，否則返回 False。
            
        異常:
            TypeError: 如果 tool_id 不是字串或 tool_instance 是 None。
        """
        pass

    def get_tool(self, tool_id: str) -> object | None:
        """
        根據工具 ID 獲取工具實例。

        參數:
            tool_id (str): 工具的唯一識別符。

        返回:
            object | None: 工具實例，如果未找到則返回 None。
        """
        pass

    def list_tools(self) -> list[str]:
        """
        列出所有已註冊的工具 ID。

        返回:
            list[str]: 已註冊工具的 ID 列表。
        """
        pass
        
    def unregister_tool(self, tool_id: str) -> bool:
        """
        取消註冊一個工具。

        參數:
            tool_id (str): 工具的唯一識別符。

        返回:
            bool: 取消註冊成功返回 True，否則返回 False。
        """
        pass
```

#### 2.1.2 行為規範

- **初始化**: 創建一個空的工具註冊表。
- **註冊工具**:
    1.  驗證 `tool_id` 是非空字串，`tool_instance` 不是 `None`。
    2.  (未來) 驗證 `tool_instance` 是否實現了標準工具接口。
    3.  將 `tool_instance` 以 `tool_id` 為鍵存儲在內部註冊表中。
    4.  如果 `tool_id` 已存在，則覆蓋原有實例，並返回 `True`。
- **獲取工具**: 根據 `tool_id` 從註冊表中查找並返回對應的工具實例。如果未找到，返回 `None`。
- **列出工具**: 返回註冊表中所有工具 ID 的列表。
- **取消註冊工具**: 從註冊表中移除指定 `tool_id` 的工具。如果工具存在並成功移除，返回 `True`；如果工具不存在，返回 `False`。

#### 2.1.3 未來擴展

- **工具生命週期回調**: 可以考慮為工具添加 `on_registered`, `on_unregistered`, `on_shutdown` 等生命週期回調方法。
- **工具分組**: 支援將工具分組管理。