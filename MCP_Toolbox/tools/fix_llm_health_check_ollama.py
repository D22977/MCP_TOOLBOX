#!/usr/bin/env python3
"""
修復 llm_health_check.py 中的 Ollama 模型列表和名稱處理錯誤

此腳本用於修復 llm_health_check.py 中與 Ollama 模型處理相關的錯誤。
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

def fix_llm_health_check_ollama_issues():
    """修復 LLM Health Check 工具中的 Ollama 相關問題"""
    llm_health_check_path = mcp_toolbox_path / "tools" / "llm_health_check.py"
    
    if not llm_health_check_path.exists():
        print(f"[FIX] 錯誤: 找不到文件 {llm_health_check_path}")
        return False
    
    # 讀取原始文件內容
    with open(llm_health_check_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定義要替換的錯誤代碼段 (模型列表處理)
    old_code_list = '''            # 獲取模型列表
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
            available_models = models_result.get("data", [])'''
    
    # 定義修復後的代碼段 (模型列表處理)
    new_code_list = '''            # 獲取模型列表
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
            
            # 修正: available_models 是一個列表，其中每個元素都是包含模型信息的字典
            # 我們需要從這些字典中提取 'model' 鍵的值來得到模型標籤列表
            available_model_tags = [model_info.get('model') for model_info in available_models if isinstance(model_info, dict)]'''
    
    # 執行替換 (模型列表處理)
    if old_code_list in content:
        content = content.replace(old_code_list, new_code_list)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法 (模型列表處理)")
    else:
        print("[FIX] 警告: 未找到預期的模型列表處理代碼段進行替換")
    
    # 定義要替換的錯誤代碼段 (模型名稱處理 1)
    old_code_name_1 = '''            # 如果沒有指定模型，使用第一個可用模型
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
            
            # 檢查指定模型是否存在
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
    
    # 定義修復後的代碼段 (模型名稱處理 1)
    new_code_name_1 = '''            # 如果沒有指定模型，使用第一個可用模型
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
                }'''
    
    # 執行替換 (模型名稱處理 1)
    if old_code_name_1 in content:
        content = content.replace(old_code_name_1, new_code_name_1)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法 (模型名稱處理 1)")
    else:
        print("[FIX] 警告: 未找到預期的模型名稱處理 1 代碼段進行替換")
    
    # 定義要替換的錯誤代碼段 (模型名稱處理 2)
    old_code_name_2 = '''            # 修復: model_name 是一個字典，需要提取 'model' 鍵的值
            model_tag = model_name.get('model') if isinstance(model_name, dict) else model_name
            
            # 嘗試生成一個簡單的響應來驗證模型
            test_prompt = "Hello, please respond with the word 'OK'."
            test_response = ollama_tool.execute("generate_response", {
                "model": model_tag,
                "prompt": test_prompt,
                "options": {"temperature": 0, "num_predict": 10} # 簡短響應
            })'''
    
    # 定義修復後的代碼段 (模型名稱處理 2)
    new_code_name_2 = '''            # 嘗試生成一個簡單的響應來驗證模型
            test_prompt = "Hello, please respond with the word 'OK'."
            test_response = ollama_tool.execute("generate_response", {
                "model": model_tag,
                "prompt": test_prompt,
                "options": {"temperature": 0, "num_predict": 10} # 簡短響應
            })'''
    
    # 執行替換 (模型名稱處理 2)
    if old_code_name_2 in content:
        content = content.replace(old_code_name_2, new_code_name_2)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法 (模型名稱處理 2)")
    else:
        print("[FIX] 警告: 未找到預期的模型名稱處理 2 代碼段進行替換")
        
    # 定義要替換的錯誤代碼段 (響應失敗處理)
    old_code_response = '''            if not test_response.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"Ollama 服務和模型 '{model_tag}' 可用，但生成響應失敗: {test_response.get('error', 'Unknown error')}"
                    }
                }'''
    
    # 定義修復後的代碼段 (響應失敗處理)
    new_code_response = '''            if not test_response.get("success"):
                return {
                    "success": True,
                    "data": {
                        "llm_type": "ollama",
                        "model_name": model_tag,
                        "available": False,
                        "details": f"Ollama 服務和模型 '{model_tag}' 可用，但生成響應失敗: {test_response.get('error', 'Unknown error')}"
                    }
                }'''
    
    # 執行替換 (響應失敗處理)
    if old_code_response in content:
        content = content.replace(old_code_response, new_code_response)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法 (響應失敗處理)")
    else:
        print("[FIX] 警告: 未找到預期的響應失敗處理代碼段進行替換")
    
    # 定義要替換的錯誤代碼段 (成功返回)
    old_code_success = '''            # 成功
            return {
                "success": True,
                "data": {
                    "llm_type": "ollama",
                    "model_name": model_name,
                    "available": True,
                    "details": f"Ollama 服務和模型 '{model_name}' 均可用且響應正常。"
                }
            }'''
    
    # 定義修復後的代碼段 (成功返回)
    new_code_success = '''            # 成功
            return {
                "success": True,
                "data": {
                    "llm_type": "ollama",
                    "model_name": model_name,
                    "available": True,
                    "details": f"Ollama 服務和模型 '{model_name}' 均可用且響應正常。"
                }
            }'''
    
    # 執行替換 (成功返回)
    if old_code_success in content:
        content = content.replace(old_code_success, new_code_success)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法 (成功返回)")
    else:
        print("[FIX] 警告: 未找到預期的成功返回代碼段進行替換")
    
    # 寫回文件
    with open(llm_health_check_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[FIX] 已更新文件: {llm_health_check_path}")
    return True

def main():
    """主函數"""
    print("[FIX] 開始修復 LLM Health Check 工具中的 Ollama 相關問題...")
    
    success = fix_llm_health_check_ollama_issues()
    
    if success:
        print("[FIX] 修復完成。請重新運行健康檢查以驗證修復效果。")
    else:
        print("[FIX] 修復失敗。")
        sys.exit(1)

if __name__ == "__main__":
    main()