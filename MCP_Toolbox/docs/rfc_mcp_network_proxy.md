# RFC: MCP 網路代理 (MCPProxy) API 與行為規範

## 1. 概述

**標題**: RFC: MCP 網路代理 (MCPProxy) API 與行為規範
**作者**: [您的姓名]
**狀態**: 草稿 (Draft)
**創建日期**: 2025-08-20
**相關組件**: `core/network/mcp_proxy.py`

### 1.1 目的

本文檔定義了 `MCPProxy` 的核心 API 接口和行為規範。其目的是為 MCP Toolbox 內的所有對外網路請求提供一個統一、安全、可配置且易於管理的代理層。

### 1.2 背景與動機

在一個複雜的 AI 工具生態系統中，工具經常需要與外部服務（如 API、LLM、資料庫）進行互動。直接在各個工具中使用 `requests` 或 `httpx` 等庫會導致以下問題：

1.  **安全風險**: 難以統一管理 API 金鑰、認證和請求限制。
2.  **配置混亂**: 各工具的超時、重試、代理設置不一致。
3.  **監控困難**: 難以追蹤和審計所有對外的網路請求。
4.  **難以測試**: 外部依賴使單元測試變得複雜。

`MCPProxy` 作為一個中心化的網路代理，旨在解決上述問題。

## 2. 核心組件 API 規範

### 2.1 `MCPProxy` 類

位於 `core/network/mcp_proxy.py`。

#### 2.1.1 初始化

```python
class MCPProxy:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化 MCPProxy。
        
        參數:
            config (dict, optional): 代理配置。
                可能的鍵:
                - base_url (str): 基礎 URL 前綴。
                - timeout (float): 請求超時時間（秒）。
                - retries (int): 重試次數。
                - api_keys (dict): 服務名到 API 金鑰的映射。
                - headers (dict): 預設請求頭。
                - proxy (str): 網路代理地址。
        """
        pass
```

#### 2.1.2 HTTP 方法

```python
    def get(self, url: str, params: Optional[Dict] = None, **kwargs) -> httpx.Response:
        """
        發送 GET 請求。
        
        參數:
            url (str): 請求的 URL。
            params (dict, optional): URL 查詢參數。
            **kwargs: 傳遞給 httpx.Client.get 的其他參數。
            
        返回:
            httpx.Response: HTTP 響應對象。
            
        異常:
            MCPProxyError: 代理相關錯誤（如配置錯誤、認證失敗）。
            httpx.TimeoutException: 請求超時。
            httpx.RequestError: 請求失敗。
        """
        pass

    def post(self, url: str, data: Optional[Any] = None, json: Optional[Any] = None, **kwargs) -> httpx.Response:
        """
        發送 POST 請求。
        參數和返回值與 GET 類似。
        """
        pass

    def put(self, url: str, data: Optional[Any] = None, json: Optional[Any] = None, **kwargs) -> httpx.Response:
        """
        發送 PUT 請求。
        參數和返回值與 GET 類似。
        """
        pass

    def delete(self, url: str, **kwargs) -> httpx.Response:
        """
        發送 DELETE 請求。
        參數和返回值與 GET 類似。
        """
        pass
```

#### 2.1.3 配置與管理

```python
    def set_api_key(self, service_name: str, api_key: str):
        """
        為特定服務設置 API 金鑰。
        
        參數:
            service_name (str): 服務名稱。
            api_key (str): API 金鑰。
        """
        pass

    def get_api_key(self, service_name: str) -> Optional[str]:
        """
        獲取特定服務的 API 金鑰。
        
        參數:
            service_name (str): 服務名稱。
            
        返回:
            str | None: API 金鑰，如果未設置則返回 None。
        """
        pass
```

## 3. 行為規範

- **統一配置**: 所有通過 `MCPProxy` 發出的請求都應繼承其初始化時的預設配置（如超時、代理）。
- **安全注入**: `MCPProxy` 應能根據請求的 URL 或服務名，自動從配置中查找並注入相應的 API 金鑰到請求頭中。
- **錯誤封裝**: 應定義 `MCPProxyError` 異常類，用於封裝代理層特有的錯誤（如金鑰缺失、配置錯誤）。
- **日誌記錄**: 應記錄所有請求的基本信息（URL、方法、狀態碼）以便監控和審計。
- **可擴展**: 設計應便於未來添加中間件（如速率限制、緩存）。

## 4. 實現建議

- **依賴**: 建議使用 `httpx` 庫作為底層 HTTP 客戶端，因其支援同步和異步操作。
- **單例模式**: 考慮將 `MCPProxy` 實現為單例，或在 `MCPToolboxManager` 中統一管理其生命週期。
- **配置文件**: 允許從外部 JSON 或 YAML 配置文件加載預設配置。

## 5. 使用示例

```python
# tool_that_needs_network.py

from core.network.mcp_proxy import MCPProxy, MCPProxyError
import json

class NetworkTool:
    def __init__(self):
        # 從環境變量或配置文件獲取配置
        self.proxy = MCPProxy({
            "timeout": 10.0,
            "retries": 3
        })
        # 為 GitHub API 設置金鑰
        self.proxy.set_api_key("github", "your_github_token_here")

    def fetch_repo_info(self, repo_name: str):
        try:
            url = f"https://api.github.com/repos/{repo_name}"
            # MCPProxy 會自動處理超時和重試
            response = self.proxy.get(url)
            response.raise_for_status()
            return response.json()
        except MCPProxyError as e:
            # 處理代理層錯誤（如金鑰錯誤）
            print(f"Proxy error: {e}")
            return None
        except httpx.RequestError as e:
            # 處理網路請求錯誤
            print(f"Request error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            return None
```