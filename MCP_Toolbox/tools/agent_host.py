#!/usr/bin/env python3
"""
AgentHost 實現 (標準工具實現)
實現 AgentHost 類，提供 LLM 代理功能。
"""

import sys
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool
from setup import register_all_tools
from tools.mcp_memory_system import MCPMemorySystem
from tools.ollama_mcp import OllamaMCP

class AgentHost(MCPStandardTool):
    """
    AgentHost: 提供 LLM 驅動的代理功能
    整合 MCP 工具箱、記憶系統和 LLM 能力。
    """

    def __init__(self, name: str = "DefaultAgentHost", description: str = "提供 LLM 驅動的代理功能", config: dict = None):
        """
        初始化 AgentHost
        :param name: AgentHost 的名稱
        :param description: AgentHost 的描述
        :param config: 配置參數
        """
        super().__init__(name, description, config)
        self.toolbox = None
        self.memory_system = None
        self.llm_client = None
        # 從配置中獲取 registry_path (如果需要)
        self.registry_path = (config or {}).get("registry_path")
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化 AgentHost，包括工具箱、記憶系統和 LLM 客戶端
        :return: 初始化成功返回 True，否則返回 False
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        try:
            print(f"[TOOL] 初始化 {self.name}...")
            
            # 1. 初始化工具箱
            print("[TOOL] 初始化工具箱...")
            self.toolbox = register_all_tools()
            if not self.toolbox:
                raise Exception("工具箱初始化失敗")
            print(f"[TOOL] 工具箱初始化成功，已註冊 {len(self.toolbox.list_tools())} 個工具")
            
            # 2. 獲取記憶系統
            print("[TOOL] 獲取記憶系統...")
            self.memory_system = self.toolbox.get_tool("mcp_memory_system")
            if not self.memory_system or not self.memory_system.initialize():
                raise Exception("記憶系統初始化失敗")
            print("[TOOL] 記憶系統初始化成功")
            
            # 3. 獲取 LLM 客戶端 (這裡使用 OllamaMCP 作為示例)
            print("[TOOL] 獲取 LLM 客戶端...")
            self.llm_client = self.toolbox.get_tool("ollama_mcp")
            if not self.llm_client or not self.llm_client.initialize():
                print("[TOOL] 警告: LLM 客戶端初始化失敗或不可用")
                # LLM 客戶端不是必需的，可以繼續
            else:
                print("[TOOL] LLM 客戶端初始化成功")
            
            self.initialized = True
            print(f"[TOOL] {self.name} 初始化成功")
            return True
            
        except Exception as e:
            print(f"[TOOL] {self.name} 初始化失敗: {e}")
            return False

    def understand_intent(self, user_request: str) -> dict:
        """
        理解用戶意圖
        :param user_request: 用戶的自然語言請求
        :return: 包含意圖和相關信息的字典
        """
        if not self.initialized:
            raise Exception("AgentHost 尚未初始化")
            
        print(f"[TOOL] 理解用戶意圖: '{user_request}'")
        
        # 簡單的意圖理解邏輯 (在實際應用中，這會更複雜，可能調用 LLM)
        intent = {
            "original_request": user_request,
            "intent": "unknown",
            "entities": [],
            "confidence": 0.0
        }
        
        # 這裡可以添加更 sophisticated 的 NLU 邏輯
        # 例如，使用正則表達式匹配關鍵詞，或調用 LLM 進行意圖分類
        
        if "任務" in user_request or "task" in user_request.lower():
            intent["intent"] = "task_management"
            intent["confidence"] = 0.8
        elif "工具" in user_request or "tool" in user_request.lower():
            intent["intent"] = "tool_invocation"
            intent["confidence"] = 0.7
        elif "記憶" in user_request or "memory" in user_request.lower():
            intent["intent"] = "memory_access"
            intent["confidence"] = 0.6
        else:
            # 如果有 LLM，可以調用它來進行更精確的意圖理解
            if self.llm_client:
                prompt = f"""
                請分析以下用戶請求，並確定其意圖：
                
                用戶請求: "{user_request}"
                
                請從以下意圖中選擇一個最匹配的，並給出置信度 (0-1):
                - task_management (任務管理)
                - tool_invocation (工具調用)
                - memory_access (記憶訪問)
                - unknown (未知)
                
                請以 JSON 格式回覆，包含 intent 和 confidence 字段。
                """.strip()
                
                try:
                    llm_response = self.llm_client.execute("generate_response", {
                        "model": "llama3", # 使用默認模型
                        "prompt": prompt,
                        "options": {"temperature": 0.5}
                    })
                    
                    if llm_response.get("success"):
                        # 嘗試解析 LLM 的 JSON 回覆
                        try:
                            llm_intent = json.loads(llm_response["data"]["response"])
                            intent.update(llm_intent)
                        except json.JSONDecodeError:
                            print(f"[TOOL] 無法解析 LLM 回覆為 JSON: {llm_response['data']['response']}")
                    else:
                        print(f"[TOOL] LLM 調用失敗: {llm_response.get('error')}")
                except Exception as e:
                    print(f"[TOOL] 調用 LLM 時發生錯誤: {e}")
            else:
                print("[TOOL] LLM 客戶端不可用，無法進行高級意圖理解")
        
        print(f"[TOOL] 意圖理解結果: {intent}")
        return intent

    def plan_and_execute(self, intent: dict) -> dict:
        """
        根據意圖制定計劃並執行
        :param intent: 由 understand_intent 生成的意圖字典
        :return: 執行結果
        """
        if not self.initialized:
            raise Exception("AgentHost 尚未初始化")
            
        print(f"[TOOL] 根據意圖制定計劃並執行: {intent}")
        
        result = {
            "success": False,
            "message": "",
            "data": None
        }
        
        original_request = intent.get("original_request", "")
        intent_type = intent.get("intent", "unknown")
        
        try:
            if intent_type == "task_management":
                # 任務管理意圖
                # 這是一個簡化的示例，實際會更複雜
                if "創建" in original_request or "create" in original_request.lower():
                    # 創建任務
                    task_description = original_request # 簡化處理
                    # 這裡應該調用 TaskManager 來創建任務
                    # 為了演示，我們直接返回成功
                    result["success"] = True
                    result["message"] = f"任務 '{task_description}' 已創建 (模擬)"
                    result["data"] = {"task_id": "task_simulated_12345"}
                elif "列表" in original_request or "list" in original_request.lower():
                    # 列出任務
                    # 這裡應該調用 TaskManager 來獲取任務列表
                    result["success"] = True
                    result["message"] = "任務列表已獲取 (模擬)"
                    result["data"] = [
                        {"task_id": "task_1", "description": "模擬任務 1", "status": "pending"},
                        {"task_id": "task_2", "description": "模擬任務 2", "status": "in_progress"}
                    ]
                else:
                    result["message"] = "任務管理意圖未完全理解"
                    
            elif intent_type == "tool_invocation":
                # 工具調用意圖
                # 這需要更複雜的工具發現和參數提取邏輯
                result["message"] = "工具調用意圖已識別 (模擬)"
                
            elif intent_type == "memory_access":
                # 記憶訪問意圖
                # 這需要從用戶請求中提取記憶的鍵或查詢條件
                result["message"] = "記憶訪問意圖已識別 (模擬)"
                
            else:
                # 未知或通用意圖
                # 可以將請求直接傳遞給 LLM 處理
                if self.llm_client:
                    llm_response = self.llm_client.execute("generate_response", {
                        "model": "llama3",
                        "prompt": original_request,
                        "options": {"temperature": 0.7}
                    })
                    
                    if llm_response.get("success"):
                        result["success"] = True
                        result["message"] = "LLM 回覆"
                        result["data"] = llm_response["data"]
                    else:
                        result["message"] = f"LLM 調用失敗: {llm_response.get('error')}"
                else:
                    result["message"] = "無法處理請求，沒有可用的 LLM 客戶端"
                    
        except Exception as e:
            result["message"] = f"執行過程中發生錯誤: {e}"
            
        print(f"[TOOL] 執行結果: {result}")
        return result

    def run(self, user_request: str) -> dict:
        """
        運行 AgentHost 的完整流程：理解意圖 -> 制定計劃 -> 執行
        :param user_request: 用戶的自然語言請求
        :return: 最終執行結果
        """
        if not self.initialized:
            raise Exception("AgentHost 尚未初始化")
            
        print(f"[TOOL] 運行完整流程，處理請求: '{user_request}'")
        
        # 1. 理解意圖
        intent = self.understand_intent(user_request)
        
        # 2. 制定計劃並執行
        result = self.plan_and_execute(intent)
        
        # 3. (可選) 將交互結果存入記憶系統
        # 這可以記錄用戶請求、Agent 的理解和最終回覆
        memory_entry = {
            "user_request": user_request,
            "agent_intent": intent,
            "agent_response": result,
            "timestamp": "2025-08-23T18:00:00Z" # 應使用實際時間戳
        }
        
        try:
            self.memory_system.execute("store", {
                "category": "agent_interactions",
                "key": f"interaction_{len(self.memory_system.list_memories('agent_interactions')) + 1}",
                "value": memory_entry,
                "metadata": {
                    "description": f"AgentHost {self.name} 與用戶的交互記錄",
                    "importance": 5
                }
            })
            print("[TOOL] 交互記錄已存入記憶系統")
        except Exception as e:
            print(f"[TOOL] 存儲交互記錄到記憶系統時出錯: {e}")
        
        return result

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能。
        
        參數:
            task (str): 要執行的任務，可以是 'run'。
            params (dict, optional): 執行參數。
                - 對於 'run': 
                    - 'user_request' (str): 用戶的自然語言請求
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            if task == "run":
                user_request = (params or {}).get('user_request')
                if not user_request:
                    return {"success": False, "error": "缺少 user_request 參數"}
                result = self.run(user_request)
                return {
                    "success": True,
                    "data": result
                }
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            error_msg = f"運行 AgentHost 時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了向後兼容，創建一個全局實例工廠
def get_agent_host(name: str = "GlobalAgentHost") -> AgentHost:
    """獲取 AgentHost 實例"""
    return AgentHost(name)

# 測試腳本入口
if __name__ == "__main__":
    print("[TEST] 測試 AgentHost...")
    
    # 創建並初始化 AgentHost
    agent_host = AgentHost("TestAgentHost")
    if not agent_host.initialize():
        print("[TEST] AgentHost 初始化失敗")
        sys.exit(1)
        
    # 測試不同的請求
    test_requests = [
        "請創建一個名為 '測試 AgentHost' 的任務",
        "列出所有待處理的任務",
        "調用 Excel 處理器工具",
        "查找關於項目進度的記憶",
        "你好，世界！"
    ]
    
    for request in test_requests:
        print("\n" + "="*50)
        print(f"[TEST] 處理請求: '{request}'")
        print("="*50)
        
        final_result = agent_host.run(request)
        
        print(f"\n[TEST] 最終結果:")
        print(json.dumps(final_result, indent=2, ensure_ascii=False))
        
    print("\n[TEST] AgentHost 測試完成。"