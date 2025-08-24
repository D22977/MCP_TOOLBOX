#!/usr/bin/env python3
"""
修復 llm_health_check.py 中的 _check_ollama 方法錯誤
"""

import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

def fix_llm_health_check_ollama_method():
    """修復 LLM Health Check 工具中的 Ollama 檢查方法"""
    llm_health_check_path = mcp_toolbox_path / "tools" / "llm_health_check.py"
    
    if not llm_health_check_path.exists():
        print(f"[FIX] 錯誤: 找不到文件 {llm_health_check_path}")
        return False
    
    # 讀取原始文件內容
    with open(llm_health_check_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定義要替換的錯誤代碼段
    old_code = '''            available_models = models_result.get("data", {}).get("models", [])
            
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
            
            # 檢查指定模型是否存在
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
    
    # 定義修復後的代碼段
    new_code = '''            # 修復: models_result["data"] 是一個列表，不是字典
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
    
    # 執行替換
    if old_code in content:
        content = content.replace(old_code, new_code)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法")
    else:
        print("[FIX] 警告: 未找到預期的代碼段進行替換，可能已被修改或文件格式有變")
        # 可以嘗試更寬鬆的匹配，但為了安全起見，這裡只做精確匹配
    
    # 寫回文件
    with open(llm_health_check_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[FIX] 已更新文件: {llm_health_check_path}")
    return True

def main():
    """主函數"""
    print("[FIX] 開始修復 LLM Health Check 工具...")
    
    success = fix_llm_health_check_ollama_method()
    
    if success:
        print("[FIX] 修復完成。請重新運行健康檢查以驗證修復效果。")
    else:
        print("[FIX] 修復失敗。")
        sys.exit(1)

if __name__ == "__main__":
    main()