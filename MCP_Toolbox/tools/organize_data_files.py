#!/usr/bin/env python3
"""
整理資料檔案和資料庫檔案
"""

import sys
import shutil
from pathlib import Path

def organize_data_files():
    """整理資料和資料庫檔案"""
    
    print("[START] 整理資料檔案和資料庫檔案...")
    
    # 需要整理的檔案映射
    files_to_organize = {
        # Mem0 和 AI 學習資料
        'ai_learning_data_demo.json': 'MCP_Toolbox/data/exports/',
        'mem0_export_demo.json': 'MCP_Toolbox/data/exports/',
        
        # Excel 相關資料庫和檔案
        'excel_reports.db': 'excel_report_converter/data/databases/',
        'analysis_result.json': 'excel_report_converter/data/results/',
        'conversion_result.json': 'excel_report_converter/data/results/',
        
        # MCP 系統資料庫
        'mcp_system.db': 'MCP_Toolbox/data/databases/',
        'sqlite_mcp_server.db': 'MCP_Toolbox/data/databases/',
        'agent_tasks.db': 'workspace/projects/mcp_enforcement_system/data/',
        
        # 配置檔案
        'mcp_config.json': 'MCP_Toolbox/config/',
        'requirements_mcp.txt': 'MCP_Toolbox/',
        
        # Excel 轉換器相關
        'excel_report_converter_mcp.py': 'excel_report_converter/',
        'excel_report_converter_mcp_old.py': 'excel_report_converter/legacy/',
        'excel_report_converter_tasks_updated.md': 'excel_report_converter/docs/',
        
        # 委派任務檔案
        'delegated_task_40d305d3_AI_人事經理.py': 'workspace/projects/mcp_enforcement_system/delegated_tasks/',
        
        # 進度和文檔檔案
        '0801_gemini_進度.txt': 'MCP_Toolbox/docs/progress/',
        '0801.txt': 'MCP_Toolbox/docs/progress/',
        '0801晚進度.txt': 'MCP_Toolbox/docs/progress/',
        '0802.txt': 'MCP_Toolbox/docs/progress/',
        'PY.txt': 'MCP_Toolbox/docs/',
        '人類控制說明書.txt': 'MCP_Toolbox/docs/',
        '啟動經理.txt': 'MCP_Toolbox/docs/',
        
        # 臨時檔案 (移到 temp 目錄)
        '新增 文字文件.txt': 'temp/',
        '新增 文字文件 (2).txt': 'temp/',
        '新增 文字文件 (3).txt': 'temp/',
    }
    
    organized_count = 0
    failed_count = 0
    skipped_count = 0
    
    for filename, target_dir in files_to_organize.items():
        source_path = Path(filename)
        target_path = Path(target_dir) / filename
        
        if source_path.exists():
            try:
                # 確保目標目錄存在
                target_path.parent.mkdir(parents=True, exist_ok=True)
                
                # 移動檔案
                shutil.move(str(source_path), str(target_path))
                print(f"[OK] {filename} -> {target_dir}")
                organized_count += 1
                
            except Exception as e:
                print(f"[ERROR] {filename} 移動失敗: {str(e)}")
                failed_count += 1
        else:
            print(f"[SKIP] {filename} 不存在，跳過")
            skipped_count += 1
    
    print(f"\n[SUMMARY] 整理結果:")
    print(f"   成功: {organized_count} 個")
    print(f"   失敗: {failed_count} 個")
    print(f"   跳過: {skipped_count} 個")
    
    return organized_count, failed_count, skipped_count

def record_to_memory():
    """記錄到記憶系統"""
    try:
        sys.path.append(str(Path("MCP_Toolbox")))
        from systems.mcp_memory_system import get_mcp_memory_system
        
        memory = get_mcp_memory_system()
        memory.add_memory(
            "用戶發現遺漏的資料檔案：ai_learning_data_demo.json, excel_reports.db, mem0_export_demo.json 等，立即進行整理",
            metadata={
                'type': 'file_management_followup',
                'user_feedback': 'found_missed_files',
                'action': 'immediate_organization'
            }
        )
        print("[OK] 已記錄到記憶系統")
        
    except Exception as e:
        print(f"[WARN] 記憶系統記錄失敗: {str(e)}")

if __name__ == '__main__':
    # 記錄到記憶系統
    record_to_memory()
    
    # 執行檔案整理
    organize_data_files()