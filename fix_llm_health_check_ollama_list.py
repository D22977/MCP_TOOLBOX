#!/usr/bin/env python3
"""
修復 llm_health_check.py 中的 Ollama 模型列表處理錯誤
"""

import sys
import json
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

def fix_llm_health_check_ollama_model_list():
    """修復 LLM Health Check 工具中的 Ollama 模型列表處理"""
    llm_health_check_path = mcp_toolbox_path / "tools" / "llm_health_check.py"
    
    if not llm_health_check_path.exists():
        print(f"[FIX] 錯誤: 找不到文件 {llm_health_check_path}")
        return False
    
    # 讀取原始文件內容
    with open(llm_health_check_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定義要替換的錯誤代碼段
    old_code = '''            # 修復: model_name 是一個字典，需要提取 'model' 鍵的值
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
    
    # 定義修復後的代碼段
    # 修復思路：
    # 1. available_models 是一個包含模型信息的字典列表，而不是字符串列表
    # 2. 需要從 available_models 中提取 'model' 鍵的值來構成一個字符串列表進行比較
    # 3. 或者直接在 available_models 列表中查找包含 model_tag 的字典
    
    new_code = '''            # 修正: available_models 是一個列表，其中每個元素都是包含模型信息的字典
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
            # 但是在返回結果時，我們可以保留原始的 model_name（可能是字典）'''
    
    # 執行替換
    if old_code in content:
        content = content.replace(old_code, new_code)
        print("[FIX] 已修復 llm_health_check.py 中的 _check_ollama 方法模型列表處理")
    else:
        print("[FIX] 警告: 未找到預期的代碼段進行替換，可能已被修改或文件格式有變")
    
    # 寫回文件
    with open(llm_health_check_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"[FIX] 已更新文件: {llm_health_check_path}")
    return True

def main():
    """主函數"""
    print("[FIX] 開始修復 LLM Health Check 工具中的 Ollama 模型列表處理...")
    
    success = fix_llm_health_check_ollama_model_list()
    
    if success:
        print("[FIX] 修復完成。請重新運行健康檢查以驗證修復效果。")
    else:
        print("[FIX] 修復失敗。")
        sys.exit(1)

if __name__ == "__main__":
    main()