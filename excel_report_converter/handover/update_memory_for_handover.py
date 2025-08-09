#!/usr/bin/env python3
"""
為交接更新記憶系統
"""

import sys
import os
sys.path.append('MCP_Toolbox')

def update_memory_for_handover():
    """為交接更新記憶"""
    
    print("🧠 為交接更新記憶系統...")
    print("=" * 50)
    
    # 重要記憶事項
    critical_memories = [
        {
            "type": "handover_critical",
            "content": "Excel報表轉換系統V3.0交接完成：六種範本已分析，快照觸發率20%，2023-11-23異常已驗證，下一步建立營造→監造轉換系統",
            "importance": "critical",
            "tags": ["handover", "v3.0", "template_analysis", "snapshot_system"]
        },
        {
            "type": "technical_achievement", 
            "content": "統一處理器完成路徑+內容雙重識別，監造'公共工程監造報表'vs營造'建築物施工日誌'，識別準確率100%",
            "importance": "high",
            "tags": ["unified_processor", "content_identification", "template_recognition"]
        },
        {
            "type": "system_architecture",
            "content": "不要重造輪子原則：利用existing enhanced_excel_parser.py，週報月報變化少現有程式可處理，只有日報表需要快照機制",
            "importance": "critical", 
            "tags": ["architecture_principle", "reuse_existing", "daily_report_focus"]
        },
        {
            "type": "anomaly_detection",
            "content": "2023-11-23已確認異常：監造35行vs營造54行，資料密度15.4%異常低，快照ID 6已創建，轉換系統需處理此類差異",
            "importance": "high",
            "tags": ["anomaly_case", "2023-11-23", "structure_difference", "conversion_challenge"]
        },
        {
            "type": "next_priority",
            "content": "Priority 1: 微調快照條件至15%以下，Priority 2: 建立營造→監造轉換系統，Priority 3: 整合週報月報處理",
            "importance": "critical",
            "tags": ["next_steps", "priority_order", "conversion_system", "snapshot_optimization"]
        }
    ]
    
    try:
        # 嘗試使用MCP記憶系統
        from core.unified_memory_startup import UnifiedMemoryStartup
        
        memory_startup = UnifiedMemoryStartup()
        if memory_startup.initialize_memory_system():
            memory_system = memory_startup.memory_system
            
            print("✅ 統一記憶系統已連接")
            
            # 添加重要記憶
            for memory in critical_memories:
                try:
                    memory_system.store_memory(
                        content=memory["content"],
                        memory_type=memory["type"],
                        importance=memory["importance"],
                        tags=memory["tags"]
                    )
                    print(f"  📝 已記錄: {memory['type']}")
                except Exception as e:
                    print(f"  ⚠️ 記錄失敗: {memory['type']} - {str(e)}")
            
            print("✅ 交接記憶更新完成")
            
        else:
            print("⚠️ 統一記憶系統初始化失敗，使用本地記錄")
            create_local_memory_backup(critical_memories)
            
    except ImportError:
        print("⚠️ MCP記憶系統不可用，使用本地記錄")
        create_local_memory_backup(critical_memories)

def create_local_memory_backup(memories):
    """創建本地記憶備份"""
    
    import json
    from datetime import datetime
    
    backup_data = {
        "handover_date": datetime.now().isoformat(),
        "version": "V3.0",
        "status": "ready_for_handover",
        "critical_memories": memories,
        "key_files": [
            "src/supervision_report_processor_v2.py",
            "templates/six_report_templates.json", 
            "HANDOVER_MEMORY.md",
            "NEXT_STEPS.md"
        ],
        "next_ai_instructions": {
            "start_with": "Priority 1: 微調快照條件",
            "avoid": ["重造輪子", "重新分析範本", "破壞現有識別邏輯"],
            "focus_on": ["營造→監造轉換", "快照優化", "週報月報整合"]
        }
    }
    
    backup_file = "MCP_Toolbox/data/handover_memory_backup.json"
    os.makedirs(os.path.dirname(backup_file), exist_ok=True)
    
    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)
    
    print(f"💾 本地記憶備份已保存: {backup_file}")

if __name__ == '__main__':
    update_memory_for_handover()