#!/usr/bin/env python3
"""
Mem0 OpenMemory 整合示例
展示如何在 MCP 工具箱中使用智能記憶功能
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# 添加 MCP 工具箱路徑
sys.path.insert(0, str(Path("MCP_Toolbox/core")))
sys.path.insert(0, str(Path("MCP_Toolbox")))

from enhanced_mcp_manager import get_enhanced_mcp_manager
from systems.mcp_memory_system import get_mcp_memory_system


def demo_mem0_integration():
    """展示 Mem0 OpenMemory 整合功能"""
    
    print("🧠 Mem0 OpenMemory 整合示例")
    print("="*60)
    
    # 1. 獲取增強版管理器
    print("\n1️⃣ 初始化增強版 MCP 管理器...")
    manager = get_enhanced_mcp_manager()
    
    # 2. 獲取記憶系統
    print("\n2️⃣ 獲取記憶系統...")
    memory_system = get_mcp_memory_system()
    
    # 3. 展示基本記憶功能
    print("\n3️⃣ 展示基本記憶功能...")
    
    # 添加一些示例記憶
    memories_to_add = [
        {
            "content": "用戶偏好使用 Excel 解析器處理營造報表",
            "metadata": {"type": "user_preference", "tool": "excel_parser"}
        },
        {
            "content": "系統在處理大型 Excel 檔案時性能較慢",
            "metadata": {"type": "performance_issue", "category": "excel_processing"}
        },
        {
            "content": "AI 合規檢查顯示需要更多 MCP 工具使用培訓",
            "metadata": {"type": "training_need", "area": "mcp_compliance"}
        }
    ]
    
    added_memories = []
    for memory_data in memories_to_add:
        result = memory_system.add_memory(
            memory_data["content"],
            metadata=memory_data["metadata"]
        )
        added_memories.append(result)
        print(f"  ✅ 添加記憶: {memory_data['content'][:30]}...")
    
    # 4. 展示記憶搜尋功能
    print("\n4️⃣ 展示記憶搜尋功能...")
    
    search_queries = [
        "Excel 處理",
        "性能問題",
        "培訓需求"
    ]
    
    for query in search_queries:
        results = memory_system.search_memories(query, limit=3)
        print(f"  🔍 搜尋 '{query}': 找到 {len(results)} 個相關記憶")
        for result in results:
            print(f"    - {result['content'][:50]}...")
    
    # 5. 展示 MCP 操作記憶
    print("\n5️⃣ 展示 MCP 操作記憶...")
    
    # 模擬一些 MCP 操作
    mcp_operations = [
        {"operation": "load_excel_parser", "status": "success", "details": "成功載入 Excel 解析器"},
        {"operation": "process_construction_report", "status": "success", "details": "處理營造報表完成"},
        {"operation": "validate_compliance", "status": "warning", "details": "合規分數 75%"}
    ]
    
    for op in mcp_operations:
        memory_result = memory_system.add_mcp_operation_memory(
            op["operation"],
            {"status": op["status"], "details": op["details"]}
        )
        print(f"  📝 記錄操作: {op['operation']} - {op['status']}")
    
    # 6. 展示 Excel 處理記憶
    print("\n6️⃣ 展示 Excel 處理記憶...")
    
    # 模擬 Excel 處理結果
    excel_results = [
        {
            "file_path": "營造日報_2025-01.xlsx",
            "result": {"status": "success", "record_count": 150, "quality_score": 0.95}
        },
        {
            "file_path": "監造週報_2025-02.xlsx", 
            "result": {"status": "success", "record_count": 75, "quality_score": 0.88}
        }
    ]
    
    for excel_data in excel_results:
        memory_result = memory_system.add_excel_processing_memory(
            excel_data["file_path"],
            excel_data["result"]
        )
        print(f"  📊 記錄 Excel 處理: {excel_data['file_path']}")
    
    # 7. 展示 AI 學習洞察
    print("\n7️⃣ 展示 AI 學習洞察...")
    
    insights = manager.get_ai_learning_insights()
    
    print(f"  📈 合規趨勢: {insights['compliance_trends']['trend']}")
    print(f"  📊 平均合規分數: {insights['compliance_trends']['average_score']:.2%}")
    print(f"  🔧 工具成功率: {insights['tool_usage_patterns']['overall_success_rate']:.2%}")
    
    print("\n  💡 系統建議:")
    for i, recommendation in enumerate(insights['recommendations'], 1):
        print(f"    {i}. {recommendation}")
    
    # 8. 展示記憶統計
    print("\n8️⃣ 展示記憶統計...")
    
    stats = memory_system.get_memory_statistics()
    print(f"  📊 總記憶數: {stats['total_memories']}")
    print(f"  🔧 記憶提供者: {stats['provider']}")
    print(f"  📋 記憶類型分布:")
    for memory_type, count in stats['memory_types'].items():
        print(f"    - {memory_type}: {count}")
    
    # 9. 展示記憶匯出功能
    print("\n9️⃣ 展示記憶匯出功能...")
    
    export_path = "mem0_export_demo.json"
    export_result = memory_system.export_memories(export_path)
    
    if export_result['success']:
        print(f"  ✅ 記憶匯出成功: {export_path}")
        print(f"  📊 匯出記憶數: {export_result['total_memories']}")
    else:
        print(f"  ❌ 記憶匯出失敗: {export_result['error']}")
    
    # 10. 展示學習資料匯出
    print("\n🔟 展示學習資料匯出...")
    
    learning_export_path = "ai_learning_data_demo.json"
    learning_result = manager.export_learning_data(learning_export_path)
    
    if learning_result['success']:
        print(f"  ✅ 學習資料匯出成功: {learning_export_path}")
        print(f"  📊 包含記憶數: {learning_result['total_memories']}")
        print(f"  🧠 包含洞察: {learning_result['insights_included']}")
    else:
        print(f"  ❌ 學習資料匯出失敗: {learning_result['error']}")
    
    # 11. 展示實際應用場景
    print("\n1️⃣1️⃣ 展示實際應用場景...")
    
    print("  🎯 場景 1: AI 協作記憶")
    manager.memory_system.add_memory(
        "昨天的 AI 創建了自適應表格插入器，今天的 AI 成功整合到工具箱中",
        metadata={"type": "ai_collaboration", "participants": ["yesterday_ai", "today_ai"]}
    )
    
    print("  🎯 場景 2: 用戶偏好學習")
    manager.memory_system.add_memory(
        "用戶經常處理營造報表，偏好使用增強版 Excel 解析器",
        metadata={"type": "user_behavior", "preference": "enhanced_excel_parser"}
    )
    
    print("  🎯 場景 3: 錯誤模式識別")
    manager.memory_system.add_memory(
        "Excel 檔案路徑包含中文時容易出現編碼錯誤",
        metadata={"type": "error_pattern", "issue": "encoding_error", "trigger": "chinese_path"}
    )
    
    # 12. 總結
    print("\n📋 Mem0 整合總結:")
    print("="*60)
    
    final_stats = memory_system.get_memory_statistics()
    
    print(f"✅ 記憶系統狀態: {'Mem0' if memory_system.memory_enabled else '本地存儲'}")
    print(f"📊 總記憶數: {final_stats['total_memories']}")
    print(f"🔧 系統版本: {final_stats['system_info']['version']}")
    print(f"💾 記憶類型: {len(final_stats['memory_types'])} 種")
    
    print("\n🎉 Mem0 OpenMemory 整合示例完成！")
    
    return {
        "success": True,
        "total_memories": final_stats['total_memories'],
        "memory_types": list(final_stats['memory_types'].keys()),
        "export_files": [export_path, learning_export_path]
    }


def demo_advanced_memory_features():
    """展示進階記憶功能"""
    
    print("\n🚀 進階記憶功能示例")
    print("="*60)
    
    memory_system = get_mcp_memory_system()
    
    # 1. 上下文感知記憶
    print("\n1️⃣ 上下文感知記憶...")
    
    context_memories = [
        {
            "content": "在處理大型 Excel 檔案時，建議先進行資料預處理",
            "context": "excel_processing",
            "metadata": {"type": "best_practice", "context": "large_files"}
        },
        {
            "content": "營造報表通常包含日期、工程項目、進度等關鍵欄位",
            "context": "construction_reports",
            "metadata": {"type": "domain_knowledge", "domain": "construction"}
        }
    ]
    
    for memory_data in context_memories:
        result = memory_system.add_memory(
            memory_data["content"],
            metadata=memory_data["metadata"]
        )
        print(f"  ✅ 添加上下文記憶: {memory_data['context']}")
    
    # 2. 時間序列記憶分析
    print("\n2️⃣ 時間序列記憶分析...")
    
    # 模擬一週的操作記憶
    import random
    from datetime import timedelta
    
    base_date = datetime.now()
    for i in range(7):
        date = base_date - timedelta(days=i)
        success_rate = random.uniform(0.7, 0.95)
        
        memory_system.add_memory(
            f"日期 {date.strftime('%Y-%m-%d')} 的系統性能: 成功率 {success_rate:.2%}",
            metadata={
                "type": "daily_performance",
                "date": date.isoformat(),
                "success_rate": success_rate
            }
        )
    
    print("  ✅ 添加 7 天的性能記憶")
    
    # 3. 記憶關聯分析
    print("\n3️⃣ 記憶關聯分析...")
    
    # 搜尋相關記憶
    performance_memories = memory_system.search_memories("性能", limit=10)
    excel_memories = memory_system.search_memories("Excel", limit=10)
    
    print(f"  📊 性能相關記憶: {len(performance_memories)} 個")
    print(f"  📊 Excel 相關記憶: {len(excel_memories)} 個")
    
    # 4. 智能建議生成
    print("\n4️⃣ 智能建議生成...")
    
    all_memories = memory_system.get_all_memories()
    
    # 分析記憶模式
    error_count = sum(1 for m in all_memories if 'error' in m.get('content', '').lower())
    success_count = sum(1 for m in all_memories if 'success' in m.get('content', '').lower())
    
    if error_count > success_count * 0.2:
        suggestion = "建議加強錯誤處理和預防機制"
    else:
        suggestion = "系統運作良好，繼續保持當前模式"
    
    print(f"  💡 智能建議: {suggestion}")
    print(f"  📊 分析基礎: {len(all_memories)} 個記憶")
    
    return True


if __name__ == '__main__':
    # 執行基本整合示例
    result = demo_mem0_integration()
    
    # 執行進階功能示例
    demo_advanced_memory_features()
    
    print(f"\n🎯 整合結果: {result}")