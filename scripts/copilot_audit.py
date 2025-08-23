#!/usr/bin/env python3
"""
Copilot Audit 腳本 (初版)
分析系統審計日誌，並可選地將結果發送給 Copilot 進行深度分析。

使用方式:
1. 定期運行此腳本以分析日誌:
   `python copilot_audit.py`

2. 手動指定要分析的日誌文件:
   `python copilot_audit.py --log-file /path/to/custom_audit.log`

3. 將分析結果發送給 Copilot (需要實現與 Copilot 的通信機制):
   `python copilot_audit.py --send-to-copilot`
"""

import sys
import json
import argparse
import os
from pathlib import Path
from datetime import datetime, timedelta

# 添加 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

# 導入 MCP 記憶系統以讀取審計信息
# from MCP_Toolbox.tools.mcp_memory_system import MCPMemorySystem

# --- 配置 ---
# 審計日誌文件路徑 (實際項目中可能是一個數據庫表或 API 端點)
DEFAULT_AUDIT_LOG_FILE = project_root / "audit_trace.json" 
# --- 配置結束 ---


def load_audit_log(log_file_path):
    """
    從文件加載審計日誌。
    """
    print(f"[AUDIT] 正在加載審計日誌: {log_file_path}")
    try:
        with open(log_file_path, 'r', encoding='utf-8') as f:
            # 假設日誌是 JSON 行 (每行一個 JSON 對象)
            logs = [json.loads(line.strip()) for line in f if line.strip()]
        print(f"[AUDIT] 成功加載 {len(logs)} 條日誌記錄。")
        return logs
    except Exception as e:
        print(f"[AUDIT] 讀取審計日誌失敗: {e}")
        return []

def analyze_logs(logs):
    """
    分析日誌，識別模式和異常。
    這是一個非常基礎的分析器。
    """
    print("[AUDIT] 正在分析日誌...")
    analysis_report = {
        "total_entries": len(logs),
        "errors": [],
        "warnings": [],
        "task_summary": {},
        "agent_summary": {},
        "time_range": {
            "start": None,
            "end": None
        }
    }
    
    for entry in logs:
        timestamp_str = entry.get("timestamp")
        if timestamp_str:
            try:
                # 假設時間戳格式為 ISO 8601
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                if analysis_report["time_range"]["start"] is None or timestamp < analysis_report["time_range"]["start"]:
                    analysis_report["time_range"]["start"] = timestamp
                if analysis_report["time_range"]["end"] is None or timestamp > analysis_report["time_range"]["end"]:
                    analysis_report["time_range"]["end"] = timestamp
            except ValueError:
                pass # 忽略無效時間戳
        
        level = entry.get("level", "INFO")
        message = entry.get("message", "")
        agent = entry.get("agent", "Unknown")
        task = entry.get("task", "Unknown Task")
        
        # 統計 Agent 和任務
        analysis_report["agent_summary"][agent] = analysis_report["agent_summary"].get(agent, 0) + 1
        analysis_report["task_summary"][task] = analysis_report["task_summary"].get(task, 0) + 1
        
        # 記錄錯誤和警告
        if level.upper() == "ERROR":
            analysis_report["errors"].append(entry)
        elif level.upper() == "WARNING":
            analysis_report["warnings"].append(entry)
            
    print("[AUDIT] 日誌分析完成。")
    return analysis_report

def format_report_for_copilot(analysis_report):
    """
    將分析報告格式化為 Copilot 易於理解的文本。
    """
    print("[AUDIT] 正在格式化報告以供 Copilot 分析...")
    
    report_text = f"# 系統審計分析報告\n\n"
    report_text += f"## 概要\n"
    report_text += f"- 總日誌條目: {analysis_report['total_entries']}\n"
    report_text += f"- 錯誤數量: {len(analysis_report['errors'])}\n"
    report_text += f"- 警告數量: {len(analysis_report['warnings'])}\n"
    if analysis_report["time_range"]["start"] and analysis_report["time_range"]["end"]:
        report_text += f"- 分析時間範圍: {analysis_report['time_range']['start'].isoformat()} to {analysis_report['time_range']['end'].isoformat()}\n"
    report_text += "\n"
    
    report_text += f"## Agent 活動摘要\n"
    for agent, count in analysis_report['agent_summary'].items():
        report_text += f"- {agent}: {count} 次活動\n"
    report_text += "\n"
    
    report_text += f"## 任務摘要\n"
    for task, count in analysis_report['task_summary'].items():
        report_text += f"- {task}: {count} 次執行\n"
    report_text += "\n"
    
    if analysis_report['errors']:
        report_text += f"## 最近的錯誤 (共 {len(analysis_report['errors'])} 條)\n"
        # 只顯示最近的幾個錯誤
        for error in analysis_report['errors'][-5:]:
            report_text += f"- [{error.get('timestamp', 'N/A')}] ({error.get('agent', 'Unknown')}) {error.get('message', 'No message')}\n"
        report_text += "\n"
        
    if analysis_report['warnings']:
        report_text += f"## 最近的警告 (共 {len(analysis_report['warnings'])} 條)\n"
        # 只顯示最近的幾個警告
        for warning in analysis_report['warnings'][-5:]:
            report_text += f"- [{warning.get('timestamp', 'N/A')}] ({warning.get('agent', 'Unknown')}) {warning.get('message', 'No message')}\n"
        report_text += "\n"
        
    report_text += "---\n"
    report_text += "Copilot, 請分析以上審計報告，並提供以下信息：\n"
    report_text += "1. 是否發現任何異常模式或趨勢？\n"
    report_text += "2. 對於錯誤和警告，有什麼潛在的根本原因和修復建議？\n"
    report_text += "3. 是否有 Agent 或任務的失敗率異常高？\n"
    report_text += "4. 對於系統的穩定性和性能，有什麼優化建議？\n"
    
    print("[AUDIT] 報告格式化完成。")
    return report_text

def send_to_copilot(report_text):
    """
    將報告發送給 Copilot。
    這是一個佔位符函數，實際實現取決於如何與 Copilot 通信。
    可能的方式：
    1. 將報告寫入一個特定文件，由 Copilot 監控讀取。
    2. 通過一個簡單的 HTTP 服務端點發送。
    3. 通過 CLI 調用 Copilot (如果 Copilot CLI 支持接收文件輸入)。
    """
    print("[AUDIT] 正在將報告發送給 Copilot...")
    # 示例：寫入文件供 Copilot 讀取
    copilot_input_file = project_root / "copilot_audit_input.md"
    try:
        with open(copilot_input_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f"[AUDIT] 報告已寫入 {copilot_input_file}，請 Copilot 查閱。")
    except Exception as e:
        print(f"[AUDIT] 無法將報告寫入文件以供 Copilot 讀取: {e}")

def main():
    """
    主函數。
    """
    parser = argparse.ArgumentParser(description="Copilot Audit: 分析系統審計日誌。")
    parser.add_argument("--log-file", default=DEFAULT_AUDIT_LOG_FILE, help="審計日誌文件路徑")
    parser.add_argument("--send-to-copilot", action="store_true", help="將分析結果發送給 Copilot")
    
    args = parser.parse_args()
    
    # 1. 加載日誌
    logs = load_audit_log(args.log_file)
    if not logs:
        print("[AUDIT] 沒有日誌可分析。")
        sys.exit(1)
        
    # 2. 分析日誌
    analysis_report = analyze_logs(logs)
    
    # 3. 格式化報告
    formatted_report = format_report_for_copilot(analysis_report)
    
    # 4. 輸出報告 (始終輸出到 stdout)
    print("\n--- Copilot Audit 分析報告 ---")
    print(formatted_report)
    
    # 5. (可選) 發送給 Copilot
    if args.send_to_copilot:
        send_to_copilot(formatted_report)

if __name__ == "__main__":
    main()