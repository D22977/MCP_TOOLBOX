#!/usr/bin/env python3
"""
測試MCP整合的資料庫管理器
"""

import sys
import os
sys.path.append('src')

from database.database_manager import DatabaseManager

def test_mcp_database_manager():
    """測試MCP整合的資料庫管理器"""
    
    print("🧪 測試MCP整合的資料庫管理器")
    print("=" * 50)
    
    # 初始化資料庫管理器
    db_manager = DatabaseManager("test_mcp_excel_reports.db")
    
    # 檢查MCP系統狀態
    print(f"🔧 MCP系統可用: {db_manager.mcp_available}")
    
    if db_manager.mcp_available:
        print("✅ MCP系統已成功整合")
        
        # 測試MCP記憶摘要
        memory_summary = db_manager.get_mcp_memory_summary()
        print(f"📝 MCP記憶摘要: {memory_summary}")
        
        # 測試MCP範本檢測（如果有測試檔案）
        test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        if os.path.exists(test_file):
            print(f"🔍 測試MCP範本檢測: {test_file}")
            detection_result = db_manager.use_mcp_template_detection(test_file)
            print(f"📊 檢測結果: {detection_result}")
        
    else:
        print("⚠️ MCP系統不可用，使用基本功能")
    
    # 測試基本資料庫功能
    print("\n📊 測試基本資料庫功能:")
    stats = db_manager.get_statistics()
    print(f"  總記錄數: {stats.get('total_records', 0)}")
    print(f"  資料庫大小: {stats.get('database_size_mb', 0)} MB")
    
    # 測試驗證統計
    validation_stats = db_manager.get_validation_statistics()
    print(f"\n✅ 驗證統計:")
    print(f"  總驗證次數: {validation_stats.get('total_validations', 0)}")
    print(f"  成功率: {validation_stats.get('success_rate', 0):.1f}%")
    print(f"  平均準確度: {validation_stats.get('average_accuracy', 0):.4f}")
    
    print("\n🎉 MCP整合資料庫管理器測試完成")

if __name__ == '__main__':
    test_mcp_database_manager()