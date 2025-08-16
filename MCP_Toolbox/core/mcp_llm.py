#!/usr/bin/env python3
"""
MCP LLM
一個符合 LangChain BaseLLM 規範的、通過 MCP 與 LLM 服務進行通訊的類別
"""

from typing import Any, List, Mapping, Optional
from langchain_core.callbacks.manager import CallbackManagerForLLMRun
from langchain_core.language_models.llms import LLM
import requests

class MCP_LLM(LLM):
    """一個與 MCP LLM 代理伺服器進行通訊的 LLM 類別"""
    
    mcp_server_url: str
    model_name: str = "llama3"  # 提供一個預設模型

    @property
    def _llm_type(self) -> str:
        return "mcp_llm"

    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """覆寫 _call 方法以與 Ollama MCP 代理伺服器通訊"""
        if stop is not None:
            # Ollama API 不直接支援 stop-sequences in non-streaming chat
            # 可以在 kwargs 中傳遞其他 Ollama 參數
            kwargs["stop"] = stop

        # 將 prompt 轉換為 Ollama /chat API 需要的 messages 格式
        messages = [{"role": "user", "content": prompt}]

        # 準備請求的 JSON payload
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": False, # 確保為非流式輸出
            **kwargs
        }

        try:
            # 向 Node.js 代理伺服器的 /chat 端點發送請求
            response = requests.post(
                f"{self.mcp_server_url}/chat",
                json=payload,
            )
            response.raise_for_status()
            
            # 解析 Ollama /api/chat 的回應格式
            # 預期格式: { "model": "...", "created_at": "...", "message": { "role": "assistant", "content": "..." }, ... }
            response_data = response.json()
            return response_data.get("message", {}).get("content", "")

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"無法連接到 MCP LLM 伺服器 ({self.mcp_server_url}/chat): {e}")
        except (KeyError, IndexError) as e:
            raise RuntimeError(f"解析 MCP LLM 伺服器回應時出錯: {e} - 收到的回應: {response.text}")

    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        """獲取 LLM 的識別參數"""
        return {"mcp_server_url": self.mcp_server_url, "model_name": self.model_name}