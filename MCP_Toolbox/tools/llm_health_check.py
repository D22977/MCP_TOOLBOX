#!/usr/bin/env python3
"""
LLM 健康檢查工具 (標準接口實現)
用於驗證配置的 LLM 服務是否可用。
"""

import os
import sys
from typing import Any, Dict, Optional
from pathlib import Path

# 添加 MCP_Toolbox 根目錄到 Python 路徑
mcp_toolbox_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_root))

from core.mcp_standard_tool import MCPStandardTool

class LLMHealthCheck(MCPStandardTool):
    """LLM 健康檢查工具，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "LLM 健康檢查", description: str = "驗證配置的 LLM 服務是否可用", config: Optional[Dict[str, Any]] = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        # 這個工具不需要特殊初始化
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行工具的主要功能：檢查 LLM 健康狀態。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                - 'llm_type' (str): 要檢查的 LLM 類型 ('ollama', 'gemini' 等)。默認為 'ollama'。
                - 'model_name' (str): 要檢查的特定模型名稱。默認為 None (使用默認模型)。
                
        返回:
            dict: 包含檢查結果的字典。
                - 'success' (bool): 檢查是否成功。
                - 'data' (dict): 詳細的檢查結果。
                    - 'llm_type' (str): 檢查的 LLM 類型。
                    - 'model_name' (str): 檢查的模型名稱。
                    - 'available' (bool): LLM 是否可用。
                    - 'details' (str): 更詳細的信息。
                - 'error' (str, optional): 如果失敗，則包含錯誤信息。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 從參數獲取 LLM 類型，默認為 'ollama'
            llm_type = (params or {}).get('llm_type', 'ollama').lower()
            model_name = (params or {}).get('model_name')
            
            print(f"[TOOL] 正在檢查 {llm_type} LLM 健康狀態...")
            
            if llm_type == 'ollama':
                return self._check_ollama(model_name)
            elif llm_type == 'gemini':
                return self._check_gemini(model_name)
            else:
                return {
                    "success": False, 
                    "error": f"不支援的 LLM 類型: {llm_type}。支援的類型: 'ollama', 'gemini'"
                }
                
        except Exception as e:
            error_msg = f"檢查 LLM 健康狀態時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def _check_ollama(self, model_name: Optional[str]) -> Dict[str, Any]:
        """檢查 Ollama LLM"""
        try:
            # 動態導入 Ollama MCP 工具以避免循環導入
            from tools.ollama_mcp import OllamaMCP
            
            # 創建一個臨時實例來進行檢查
            ollama_tool = OllamaMCP("Temp Ollama Checker")
            
            # 初始化 Ollama 工具
            if not ollama_tool.initialize():
                return {
                    "success": True, # 工具本身初始化成功
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_name or "default",
                        "available": False,
                        "details": "Ollama 服務不可用或未正確配置。"
                    }
                }
            
            # 獲取模型列表
            models_result = ollama_tool.execute("list_models", {})
            if not models_result.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_name or "default",
                        "available": False,
                        "details": f"無法獲取模型列表: {models_result.get('error', 'Unknown error')}"
                    }
                }
            
            # 修復: models_result["data"] 是一個列表，不是字典
            # available_models = models_result.get("data", {}).get("models", [])
            available_models = models_result.get("data", [])
            
            # 如果沒有指定模型，使用第一個可用模型
            if not model_name:
                if available_models:
                    model_name = available_models[0]
                else:
                    return {
                        "success": True,
                        "data": {
                            "llm_type": "ollama",
                            "model_name": "default",
                            "available": False,
                            "details": "Ollama 服務可用，但沒有找到任何已拉取的模型。"
                        }
                    }
            
            # 修正: available_models 是一個列表，其中每個元素都是包含模型信息的字典
            # 我們需要從這些字典中提取 'model' 鍵的值來得到模型標籤列表
            available_model_tags = [model_info.get('model') for model_info in available_models if isinstance(model_info, dict)]
            
            # 修正: model_name 可能是字符串或字典
            # 如果是字典，提取 'model' 鍵的值；如果是字符串，直接使用
            model_tag = model_name.get('model') if isinstance(model_name, dict) else model_name
            
            # 檢查指定模型是否存在於可用模型標籤列表中
            if model_tag not in available_model_tags:
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"模型 '{model_tag}' 未找到。可用模型: {available_model_tags}"
                    }
                }
                
            # 如果找到了模型，則使用完整的模型信息（字典）
            # 在調用 ollama_tool.execute 時，我們將傳遞 model_tag（字符串）
            # 但是在返回結果時，我們可以保留原始的 model_name（可能是字典）
            
            # 修復: model_name 是一個字典，需要提取 'model' 鍵的值
            model_tag = model_name.get('model') if isinstance(model_name, dict) else model_name
            
            # 嘗試生成一個簡單的響應來驗證模型
            test_prompt = "Hello, please respond with the word 'OK'."
            test_response = ollama_tool.execute("generate_response", {
                "model": model_tag,
                "prompt": test_prompt,
                "options": {"temperature": 0, "num_predict": 10} # 簡短響應
            })
            
            if not test_response.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"Ollama 服務和模型 '{model_tag}' 可用，但生成響應失敗: {test_response.get('error', 'Unknown error')}"
                    }
                }
            
            # 成功
            return {
                "success": True,
                "data": {
                    "llm_type": "ollama",
                    "model_name": model_name,
                    "available": True,
                    "details": f"Ollama 服務和模型 '{model_name}' 均可用且響應正常。"
                }
            }
            
        except ImportError:
            return {
                "success": False,
                "error": "無法導入 OllamaMCP 工具。請檢查工具是否正確安裝。"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"檢查 Ollama 時發生錯誤: {e}"
            }

    def _check_gemini(self, model_name: Optional[str]) -> Dict[str, Any]:
        """檢查 Gemini LLM (示意性實現)"""
        # 這是一個示意性實現，實際情況會更複雜
        # 需要檢查 GOOGLE_API_KEY 環境變量等
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            return {
                "success": True,
                "data": {
                    "llm_type": "gemini",
                    "model_name": model_name or "default",
                    "available": False,
                    "details": "GOOGLE_API_KEY 環境變量未設置。"
                }
            }
        
        # 這裡可以添加對 Gemini API 的實際調用來進行更徹底的檢查
        # 為了簡化，我們假設只要有 API Key 就可用
        return {
            "success": True,
            "data": {
                "llm_type": "gemini",
                "model_name": model_name or "default",
                "available": True,
                "details": "GOOGLE_API_KEY 已設置。假設 Gemini 服務可用。"
            }
        }

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        # 這個工具不需要特殊清理
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
llm_health_check = LLMHealthCheck()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    checker = LLMHealthCheck()
    if checker.initialize():
        result = checker.execute("", {"llm_type": "ollama"})
        print("測試結果:", result)
    else:
        print("工具初始化失敗")