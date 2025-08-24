#!/usr/bin/env python3
"""
修復 llm_health_check.py 中的 Ollama 模型名稱處理錯誤
"""

import sys
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

def fix_llm_health_check_ollama_model_name():
    """修復 LLM Health Check 工具中的 Ollama 模型名稱處理"""
    llm_health_check_path = mcp_toolbox_path / "tools" / "llm_health_check.py"
    
    if not llm_health_check_path.exists():
        print(f"[FIX] 錯誤: 找不到文件 {llm_health_check_path}")
        return False
    
    # 讀取原始文件內容
    with open(llm_health_check_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定義要替換的錯誤代碼段 (第一處)
    old_code_1 = '''            # 檢查指定模型是否存在
            # 修復: available_models 是一個字符串列表，直接檢查即可
            if model_name not in available_models:
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_name,
                        "available": False,
                        "details": f"模型 '{model_name}' 未找到。可用模型: {available_models}"
                    }
                }'''
    
    # 定義修復後的代碼段 (第一處)
    new_code_1 = '''            # 修復: model_name 是一個字典，需要提取 'model' 鍵的值
            model_tag = model_name.get('model') if isinstance(model_name, dict) else model_name
            
            # 檢查指定模型是否存在
            # 修復: available_models 是一個字符串列表，直接檢查即可
            if model_tag not in available_models:
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"模型 '{model_tag}' 未找到。可用模型: {available_models}"
                    }
                }'''
    
    # 執行替換 (第一處)
    if old_code_1 in content:
        content = content.replace(old_code_1, new_code_1)
        print("[FIX] 已修復 llm_health_check.py 中的第一處 _check_ollama 方法")
    else:
        print("[FIX] 警告: 未找到預期的第一處代碼段進行替換")
    
    # 定義要替換的錯誤代碼段 (第二處)
    old_code_2 = '''            # 嘗試生成一個簡單的響應來驗證模型
            test_prompt = "Hello, please respond with the word 'OK'."
            test_response = ollama_tool.execute("generate_response", {
                "model": model_name,
                "prompt": test_prompt,
                "options": {"temperature": 0, "num_predict": 10} # 簡短響應
            })'''
    
    # 定義修復後的代碼段 (第二處)
    new_code_2 = '''            # 修復: model_name 是一個字典，需要提取 'model' 鍵的值
            model_tag = model_name.get('model') if isinstance(model_name, dict) else model_name
            
            # 嘗試生成一個簡單的響應來驗證模型
            test_prompt = "Hello, please respond with the word 'OK'."
            test_response = ollama_tool.execute("generate_response", {
                "model": model_tag,
                "prompt": test_prompt,
                "options": {"temperature": 0, "num_predict": 10} # 簡短響應
            })'''
    
    # 執行替換 (第二處)
    if old_code_2 in content:
        content = content.replace(old_code_2, new_code_2)
        print("[FIX] 已修復 llm_health_check.py 中的第二處 _check_ollama 方法")
    else:
        print("[FIX] 警告: 未找到預期的第二處代碼段進行替換")
        
    # 定義要替換的錯誤代碼段 (第三處) - 響應失敗處理
    old_code_3 = '''            if not test_response.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_name,
                        "available": False,
                        "details": f"Ollama 服務和模型 '{model_name}' 可用，但生成響應失敗: {test_response.get('error', 'Unknown error')}"
                    }
                }'''
    
    # 定義修復後的代碼段 (第三處)
    new_code_3 = '''            if not test_response.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"Ollama 服務和模型 '{model_tag}' 可用，但生成響應失敗: {test_response.get('error', 'Unknown error')}"
                    }
                }'''
    
    # 執行替換 (第三處)
    if old_code_3 in content:
        content = content.replace(old_code_3, new_code_3)
        print("[FIX] 已修復 llm_health_check.py 中的第三處 _check_ollama 方法")
    else:
        print("[FIX] 警告: 未找到預期的第三處代碼段進行替換")
    
    # 寫回文件
    with open(llm_health_check_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[FIX] 已更新文件: {llm_health_check_path}")
    return True

def main():
    """主函數"""
    print("[FIX] 開始修復 LLM Health Check 工具中的 Ollama 模型名稱處理...")
    
    success = fix_llm_health_check_ollama_model_name()
    
    if success:
        print("[FIX] 修復完成。請重新運行健康檢查以驗證修復效果。")
    else:
        print("[FIX] 修復失敗。")
        sys.exit(1)

if __name__ == "__main__":
    main()