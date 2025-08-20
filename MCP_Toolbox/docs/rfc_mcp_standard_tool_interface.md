# RFC: MCP 標準工具接口

## 1. 概述

**標題**: RFC: MCP 標準工具接口
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-20
**相關組件**: MCP Toolbox Tools

### 1.1 目的

本文檔定義了所有 MCP 工具應遵循的標準接口。其目的是提高工具的一致性、可替換性和可管理性，簡化 `MCPToolboxManager` 的管理邏輯。

### 1.2 背景與動機

目前的工具實現沒有強制的基類，這雖然提供了靈活性，但也導致了接口的不一致性。通過定義一個標準接口，可以：

1.  **提高一致性**: 所有工具都有統一的初始化、執行和清理方式。
2.  **增強可管理性**: `MCPToolboxManager` 可以更可靠地管理工具生命週期。
3.  **簡化開發**: 為工具開發者提供清晰的指導。

## 2. 標準工具接口定義

建議所有 MCP 工具實現以下接口或繼承一個提供這些方法的基類。

### 2.1 接口方法

```python
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class MCPStandardTool(ABC):
    """
    MCP 標準工具接口 (抽象基類)。
    所有工具都應實現此接口或繼承此基類。
    """

    @abstractmethod
    def __init__(self, name: str, description: str = "", config: Optional[Dict[str, Any]] = None):
        """
        初始化工具。
        
        參數:
            name (str): 工具的名稱。
            description (str, optional): 工具的描述。預設為 ""。
            config (dict, optional): 工具的配置參數。預設為 None。
        """
        self.name = name
        self.description = description
        self.config = config or {}
        self.initialized = False

    @abstractmethod
    def initialize(self) -> bool:
        """
        初始化工具的內部資源或連接。
        這在工具註冊後、首次使用前調用。
        
        返回:
            bool: 初始化成功返回 True，否則返回 False。
        """
        pass

    @abstractmethod
    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行工具的主要功能。
        
        參數:
            task (str): 要執行的任務描述。
            params (dict, optional): 執行任務所需的參數。預設為 None。
            
        返回:
            dict: 執行結果，通常包含 'success' (bool), 'data' (Any), 'error' (str, optional) 等鍵。
        """
        pass

    @abstractmethod
    def cleanup(self) -> bool:
        """
        清理工具佔用的資源或連接。
        這在工具被取消註冊或應用程式關閉前調用。
        
        返回:
            bool: 清理成功返回 True，否則返回 False。
        """
        pass

    def get_info(self) -> Dict[str, Any]:
        """
        獲取工具的基本資訊。
        
        返回:
            dict: 包含工具名稱、描述、配置等資訊的字典。
        """
        return {
            "name": self.name,
            "description": self.description,
            "config": self.config,
            "initialized": self.initialized
        }
```

### 2.2 行為規範

- **`__init__`**: 應完成最基本的屬性設置，不應進行耗時的操作（如建立網路連接）。
- **`initialize`**: 應在工具準備好被使用時調用，用於建立連接、載入資源等。應具有冪等性（多次調用結果一致）。
- **`execute`**: 這是工具的核心方法，用於執行具體任務。應盡可能處理內部異常，並通過返回字典報告成功或失敗。
- **`cleanup`**: 應釋放 `initialize` 中佔用的資源。應具有冪等性。
- **`get_info`**: 提供工具的元數據，方便管理和調試。

### 2.3 實現示例

以下是一個實現 `MCPStandardTool` 接口的工具示例：

```python
# tools/demo_standard_tool.py
from typing import Any, Dict, Optional
import time

class DemoStandardTool(MCPStandardTool):
    def __init__(self, name: str, description: str = "", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        self.connection = None

    def initialize(self) -> bool:
        if self.initialized:
            return True
        try:
            # 模擬建立連接
            print(f"[{self.name}] 初始化連接...")
            time.sleep(0.1) # 模擬延遲
            self.connection = "Simulated Connection Object"
            self.initialized = True
            print(f"[{self.name}] 連接初始化成功。")
            return True
        except Exception as e:
            print(f"[{self.name}] 連接初始化失敗: {e}")
            return False

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            print(f"[{self.name}] 執行任務: {task}")
            # 模擬執行
            time.sleep(0.05)
            result_data = f"Task '{task}' executed with params {params}. Result: OK"
            return {"success": True, "data": result_data}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        if not self.initialized:
            return True
        try:
            # 模擬關閉連接
            print(f"[{self.name}] 關閉連接...")
            time.sleep(0.05)
            self.connection = None
            self.initialized = False
            print(f"[{self.name}] 連接已關閉。")
            return True
        except Exception as e:
            print(f"[{self.name}] 關閉連接失敗: {e}")
            return False
```