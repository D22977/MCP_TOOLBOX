#!/usr/bin/env python3
"""
修復版 MCPProxy
為 MCP Toolbox 提供統一、安全的網路請求接口。
"""

import os
import httpx
from typing import Any, Dict, Optional

class MCPProxyError(Exception):
    """MCPProxy 特有的異常類"""
    pass

class MCPProxy:
    """
    MCP 網路代理類。
    為所有對外的 HTTP/HTTPS 請求提供統一的入口。
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化 MCPProxy。
        
        參數:
            config (dict, optional): 代理配置。
                - timeout (float): 請求超時時間（秒）。
                - retries (int): 重試次數。
                - api_keys (dict): 服務名到 API 金鑰的映射。
                - headers (dict): 預設請求頭。
                - proxy (str): 網路代理地址 (如 "http://proxy.example.com:8080")。
        """
        self.config = config or {}
        self.timeout = self.config.get("timeout", 10.0)
        self.retries = self.config.get("retries", 3)
        self.api_keys = self.config.get("api_keys", {})
        self.default_headers = self.config.get("headers", {})
        self.proxy_url = self.config.get("proxy")
        
        # 初始化 httpx 客戶端
        # 修復：正確使用 httpx 的參數
        # httpx 支持異步和同步，這裡以同步為例
        # httpx 的 proxies 參數需要一個字典，或者在 mounts 中設置
        # 為了簡化，我們直接傳入 proxies 字符串（如果有的話）
        httpx_kwargs = {
            "timeout": self.timeout,
            "headers": self.default_headers
        }
        # 如果有 proxy_url，則設置
        if self.proxy_url:
            httpx_kwargs["proxies"] = self.proxy_url
            
        self.client = httpx.Client(**httpx_kwargs)
        
        print("[MCPProxy] 初始化完成")

    def set_api_key(self, service_name: str, api_key: str):
        """
        為特定服務設置 API 金鑰。
        
        參數:
            service_name (str): 服務名稱。
            api_key (str): API 金鑰。
        """
        self.api_keys[service_name] = api_key
        print(f"[MCPProxy] 已為服務 '{service_name}' 設置 API 金鑰")

    def get_api_key(self, service_name: str) -> Optional[str]:
        """
        獲取特定服務的 API 金鑰。
        
        參數:
            service_name (str): 服務名稱。
            
        返回:
            str | None: API 金鑰，如果未設置則返回 None。
        """
        return self.api_keys.get(service_name)

    def _make_request(self, method: str, url: str, **kwargs) -> httpx.Response:
        """
        內部方法：執行 HTTP 請求，包含重試邏輯。
        """
        # TODO: 實現更複雜的金鑰注入邏輯，例如根據 URL 前綴匹配服務
        # 這裡是一個簡化的示例：假設服務名是 'github'
        if 'github.com' in url:
            api_key = self.get_api_key('github')
            if api_key:
                kwargs.setdefault('headers', {})['Authorization'] = f'token {api_key}'
        
        last_exception = None
        for attempt in range(self.retries + 1):
            try:
                print(f"[MCPProxy] 嘗試 {attempt+1}/{self.retries+1}: {method.upper()} {url}")
                response = self.client.request(method, url, **kwargs)
                print(f"[MCPProxy] 請求成功: {response.status_code}")
                return response
            except httpx.TimeoutException as e:
                print(f"[MCPProxy] 請求超時 (嘗試 {attempt+1}): {e}")
                last_exception = e
            except httpx.RequestError as e:
                print(f"[MCPProxy] 請求錯誤 (嘗試 {attempt+1}): {e}")
                last_exception = e
            except Exception as e:
                print(f"[MCPProxy] 未知錯誤 (嘗試 {attempt+1}): {e}")
                last_exception = e
        
        # 所有重試都失敗了
        raise last_exception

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
            MCPProxyError: 代理相關錯誤。
            httpx.TimeoutException: 請求超時。
            httpx.RequestError: 請求失敗。
        """
        return self._make_request("GET", url, params=params, **kwargs)

    def post(self, url: str, data: Optional[Any] = None, json: Optional[Any] = None, **kwargs) -> httpx.Response:
        """
        發送 POST 請求。
        參數和返回值與 GET 類似。
        """
        return self._make_request("POST", url, data=data, json=json, **kwargs)

    def put(self, url: str, data: Optional[Any] = None, json: Optional[Any] = None, **kwargs) -> httpx.Response:
        """
        發送 PUT 請求。
        參數和返回值與 GET 類似。
        """
        return self._make_request("PUT", url, data=data, json=json, **kwargs)

    def delete(self, url: str, **kwargs) -> httpx.Response:
        """
        發送 DELETE 請求。
        參數和返回值與 GET 類似。
        """
        return self._make_request("DELETE", url, **kwargs)
        
    def close(self):
        """關閉底層的 HTTP 客戶端"""
        self.client.close()
        print("[MCPProxy] 連接已關閉")

# 全局實例 (可選，或由 MCPToolboxManager 管理)
# mcp_proxy = MCPProxy()