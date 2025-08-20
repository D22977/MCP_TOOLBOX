#!/usr/bin/env python3
"""
Ollama MCP 整合示例
演示如何在 MCP 工具箱中使用 Ollama LLM 服務
"""

import sys
import os
import asyncio

# 設置環境變量以解決編碼問題
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 添加當前目錄到 Python 路徑
sys.path.insert(0, '.')

# 導入 MCP 工具箱
from MCP_Toolbox.core import toolbox_manager
from MCP_Toolbox.tools.ollama_mcp import OllamaMCP

async def demonstrate_ollama_integration():
    """演示 Ollama MCP 整合"""
    print("[DEMO] Ollama MCP 整合演示")
    print("=" * 50)
    
    # 檢查工具箱中的工具
    print("[INFO] 檢查 MCP 工具箱...")
    available_tools = toolbox_manager.list_available_tools()
    print(f"[OK] 可用工具: {list(available_tools.keys())}")
    
    # 獲取 Ollama 工具實例
    print("\n[INFO] 獲取 Ollama 工具...")
    ollama_tool = toolbox_manager.get_tool("ollama")
    if not ollama_tool:
        print("[WARNING] 未找到 Ollama 工具，創建新實例...")
        ollama_tool = OllamaMCP()
    
    # 列出可用模型
    print("\n[INFO] 獲取可用模型列表...")
    models = await ollama_tool.list_models()
    if models:
        print(f"[OK] 找到 {len(models)} 個模型:")
        for model in models[:5]:  # 顯示前5個模型
            print(f"  - {model['name']}")
    else:
        print("[WARNING] 未找到可用模型")
        print("[INFO] 請確保:")
        print("   1. Ollama 服務已安裝並運行")
        print("   2. 至少有一個模型已拉取 (運行: ollama pull llama3)")
        return
    
    # 測試文本生成
    print("\n[TEST] 測試文本生成...")
    response = await ollama_tool.generate_response(
        prompt="用一句話解釋人工智能的未來發展趨勢",
        options={"temperature": 0.7, "max_tokens": 150}
    )
    
    if response["success"]:
        print(f"[OK] 生成成功:")
        print(f"   模型: {response['model']}")
        print(f"   回應: {response['response']}")
        print(f"   處理時間: {response['total_duration']/1e9:.2f} 秒")
    else:
        print(f"[ERROR] 生成失敗: {response['error']}")
    
    # 測試對話功能
    print("\n[TEST] 測試對話功能...")
    messages = [
        {"role": "user", "content": "什麼是機器學習？"},
    ]
    
    chat_response = await ollama_tool.chat(messages)
    if chat_response["success"]:
        print(f"[OK] 對話成功:")
        print(f"   模型: {chat_response['model']}")
        print(f"   回應: {chat_response['message'].get('content', '')}")
        print(f"   處理時間: {chat_response['total_duration']/1e9:.2f} 秒")
    else:
        print(f"[ERROR] 對話失敗: {chat_response['error']}")
    
    # 測試嵌入向量功能
    print("\n[TEST] 測試嵌入向量功能...")
    embedding_response = await ollama_tool.embeddings(
        prompt="人工智能是未來科技發展的重要方向"
    )
    
    if embedding_response["success"]:
        print(f"[OK] 嵌入向量生成成功:")
        print(f"   模型: {embedding_response['model']}")
        print(f"   向量維度: {len(embedding_response['embedding'])}")
        print(f"   前5個值: {embedding_response['embedding'][:5]}")
    else:
        print(f"[ERROR] 嵌入向量生成失敗: {embedding_response['error']}")
    
    # 保存對話歷史到記憶系統
    print("\n[INFO] 保存對話歷史到記憶系統...")
    memory_tool = toolbox_manager.get_tool("memory")
    if memory_tool:
        conversation_history = {
            "messages": messages,
            "responses": [
                response.get("response", ""),
                chat_response.get("message", {}).get("content", "")
            ],
            "timestamp": "2025-08-20T10:00:00Z"
        }
        
        success = memory_tool.store_memory(
            category="ollama_conversations",
            key="demo_conversation_001",
            value=conversation_history,
            metadata={"model": response.get("model", "unknown")},
            importance=8
        )
        
        if success:
            print("[OK] 對話歷史已保存到記憶系統")
        else:
            print("[ERROR] 對話歷史保存失敗")
    else:
        print("[WARNING] 記憶系統工具不可用")
    
    # 關閉連接
    await ollama_tool.close()
    print("\n[SUCCESS] Ollama MCP 整合演示完成!")

def setup_instructions():
    """設置說明"""
    print("[SETUP] Ollama MCP 子模組設置說明")
    print("=" * 50)
    print("1. 安裝 Ollama:")
    print("   訪問 https://ollama.com 下載並安裝 Ollama")
    print()
    print("2. 拉取模型:")
    print("   運行命令: ollama pull llama3")
    print("   或選擇其他模型: ollama pull gemma2")
    print()
    print("3. 啟動 Ollama 服務:")
    print("   Ollama 通常會在安裝後自動運行")
    print("   檢查狀態: ollama list")
    print()
    print("4. 環境變量配置 (可選):")
    print("   - OLLAMA_BASE_URL: Ollama 服務地址 (默認: http://localhost:11434)")
    print("   - OLLAMA_MODEL: 默認使用的模型 (默認: llama3)")
    print()
    print("5. 運行演示:")
    print("   python ollama_mcp_demo.py")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        setup_instructions()
    else:
        asyncio.run(demonstrate_ollama_integration())