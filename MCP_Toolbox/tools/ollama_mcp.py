#!/usr/bin/env python3
"""
更新版 Ollama MCP 工具 (標準接口實現)
提供與 Ollama LLM 服務的集成接口。
專注於同步操作以適配標準工具接口。
"""

import json
import os
import httpx
from typing import Dict, Any, List, Optional
from core.mcp_standard_tool import MCPStandardTool
from core.network.mcp_proxy import MCPProxy # 使用修復版的 MCPProxy

class OllamaMCP(MCPStandardTool):
    """Ollama MCP 工具類，實現標準工具接口"""

    def __init__(self, name: str = "Ollama MCP", description: str = "提供與 Ollama LLM 服務的集成接口", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        
        self.base_url = self.config.get("base_url") or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = self.config.get("model") or os.getenv("OLLAMA_MODEL", "llama3")
        
        # 優先使用 MCPProxy
        try:
            # 配置 MCPProxy
            proxy_config = {
                "timeout": self.config.get("timeout", 120.0), # Ollama 請求可能較慢
                "retries": self.config.get("retries", 3)
            }
            self.client = MCPProxy(proxy_config)
            self.use_mcp_proxy = True
            print(f"[TOOL] {self.name} 使用 MCPProxy")
        except Exception as e:
            print(f"[TOOL] {self.name} 無法初始化 MCPProxy，回退到 httpx.Client: {e}")
            self.client = httpx.Client(timeout=self.config.get("timeout", 120.0))
            self.use_mcp_proxy = False
            
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        # 檢查 Ollama 服務是否可達
        try:
            if self.use_mcp_proxy:
                response = self.client.get(f"{self.base_url}/api/tags")
            else:
                response = self.client.get(f"{self.base_url}/api/tags")
            
            if self.use_mcp_proxy:
                # MCPProxy 返回的是 httpx.Response
                response.raise_for_status()
            else:
                response.raise_for_status()
                
            print(f"[TOOL] {self.name} 初始化成功，Ollama 服務可用")
            self.initialized = True
            return True
        except Exception as e:
            print(f"[TOOL] {self.name} 初始化失敗，無法連接到 Ollama 服務: {e}")
            return False

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行 Ollama LLM 相關操作。
        注意：為了適配同步的標準接口，這裡只執行同步操作。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        params = params or {}
        
        try:
            if task == "list_models":
                # 同步列出模型
                result = self._list_models_sync()
                return {"success": True, "data": result}
                
            elif task == "generate_response":
                prompt = params.get("prompt")
                model = params.get("model")
                options = params.get("options", {})
                
                if not prompt:
                    return {"success": False, "error": "generate_response 操作需要 prompt 參數"}
                    
                # 同步生成回應
                result = self._generate_response_sync(prompt, model, options)
                return result # _generate_response_sync 已經返回了標準格式
                
            elif task == "chat":
                messages = params.get("messages")
                model = params.get("model")
                options = params.get("options", {})
                
                if not messages:
                    return {"success": False, "error": "chat 操作需要 messages 參數"}
                    
                # 同步對話
                result = self._chat_sync(messages, model, options)
                return result # _chat_sync 已經返回了標準格式
                
            elif task == "embeddings":
                prompt = params.get("prompt")
                model = params.get("model")
                
                if not prompt:
                    return {"success": False, "error": "embeddings 操作需要 prompt 參數"}
                    
                # 同步生成嵌入
                result = self._embeddings_sync(prompt, model)
                return result # _embeddings_sync 已經返回了標準格式
                
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        """
        清理資源，關閉客戶端連接。
        """
        try:
            if hasattr(self.client, 'close'):
                self.client.close()
        except Exception as e:
            print(f"[TOOL] 關閉 {self.name} 客戶端時出錯: {e}")
            
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

    # --- 同步方法實現 ---
    
    def _list_models_sync(self) -> List[Dict[str, Any]]:
        """同步列出可用的模型"""
        try:
            if self.use_mcp_proxy:
                response = self.client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
            else:
                response = self.client.get(f"{self.base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                
            print(f"[TOOL] 獲取到 {len(data.get('models', []))} 個模型")
            return data.get('models', [])
        except Exception as e:
            print(f"[TOOL] 獲取模型列表失敗: {e}")
            return []

    def _generate_response_sync(self, prompt: str, model: str = None, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """同步生成文本回應"""
        try:
            model = model or self.model
            options = options or {}
            
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": options
            }
            
            print(f"[TOOL] 向模型 {model} 發送請求...")
            if self.use_mcp_proxy:
                response = self.client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                result = response.json()
            else:
                response = self.client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                result = response.json()
                
            print(f"[TOOL] 成功獲取模型回應")
            return {
                "success": True,
                "model": model,
                "response": result.get("response", ""),
                "total_duration": result.get("total_duration", 0),
                "prompt_eval_count": result.get("prompt_eval_count", 0),
                "eval_count": result.get("eval_count", 0)
            }
        except Exception as e:
            print(f"[TOOL] 生成回應失敗: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _chat_sync(self, messages: List[Dict[str, str]], model: str = None, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """同步進行對話"""
        try:
            model = model or self.model
            options = options or {}
            
            payload = {
                "model": model,
                "messages": messages,
                "stream": False,
                "options": options
            }
            
            print(f"[TOOL] 與模型 {model} 進行對話...")
            if self.use_mcp_proxy:
                response = self.client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                result = response.json()
            else:
                response = self.client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
                result = response.json()
                
            print(f"[TOOL] 成功獲取對話回應")
            return {
                "success": True,
                "model": model,
                "message": result.get("message", {}),
                "total_duration": result.get("total_duration", 0),
                "prompt_eval_count": result.get("prompt_eval_count", 0),
                "eval_count": result.get("eval_count", 0)
            }
        except Exception as e:
            print(f"[TOOL] 對話失敗: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _embeddings_sync(self, prompt: str, model: str = None) -> Dict[str, Any]:
        """同步生成嵌入向量"""
        try:
            model = model or self.model
            
            payload = {
                "model": model,
                "prompt": prompt
            }
            
            print(f"[TOOL] 為模型 {model} 生成嵌入向量...")
            if self.use_mcp_proxy:
                response = self.client.post(f"{self.base_url}/api/embeddings", json=payload)
                response.raise_for_status()
                result = response.json()
            else:
                response = self.client.post(f"{self.base_url}/api/embeddings", json=payload)
                response.raise_for_status()
                result = response.json()
                
            print(f"[TOOL] 成功生成嵌入向量")
            return {
                "success": True,
                "model": model,
                "embedding": result.get("embedding", [])
            }
        except Exception as e:
            print(f"[TOOL] 生成嵌入向量失敗: {e}")
            return {
                "success": False,
                "error": str(e)
            }

# 工具實例 (為了兼容舊的導入方式)
ollama_mcp = OllamaMCP()