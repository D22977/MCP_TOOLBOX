#!/usr/bin/env python3
"""
測試智能營造監造轉換器
"""

import sys
from pathlib import Path

# 添加路徑
sys.path.append(str(Path(__file__).parent / "src" / "intelligent_converter"))

try:
    from intelligent_construction_supervision_converter import IntelligentConstructionToSupervisionConverter
    
    print("🧠 智能營造監造轉換器測試")
    print("=" * 50)
    
    # 初始化轉換器
    converter = IntelligentConstructionToSupervisionConverter()
    
    # 測試單日轉換
    test_date = "2024-02-04"
    print(f"\n🚀 測試單日轉換: {test_date}")
    result = converter.convert_single_date(test_date)
    
    if result['success']:
        print(f"\n✅ 單日轉換成功!")
        print(f"📊 準確率: {result['accuracy_score']:.1f}%")
        print(f"⏱️ 處理時間: {result['processing_time']:.2f}秒")
        print(f"🔧 使用MCP工具: {len(result['mcp_tools_used'])}個")
        print(f"📄 輸出檔案: {result['output_file']}")
    else:
        print(f"\n❌ 單日轉換失敗: {result['error']}")
    
    # 顯示MCP工具使用統計
    stats = converter.get_mcp_usage_stats()
    print(f"\n📈 MCP工具使用統計:")
    for tool, count in stats['mcp_tool_usage'].items():
        print(f"  {tool}: {count} 次")
    
    print(f"\n🎯 系統狀態: {stats['python_stdlib_usage']}")
    print(f"🔧 註冊MCP工具: {stats['mcp_tools_registered']} 個")
    
    # 測試批量轉換 (小範圍)
    print(f"\n📅 測試批量轉換: 2024-02")
    batch_result = converter.convert_monthly("2024-02")
    
    print(f"📊 批量結果:")
    print(f"  總日期: {batch_result['total_dates']}")
    print(f"  成功轉換: {batch_result['successful_conversions']}")
    print(f"  成功率: {batch_result['success_rate']:.1f}%")
    print(f"  平均準確率: {batch_result['average_accuracy']:.1f}%")
    
    print(f"\n🎉 智能轉換器測試完成!")
    
except ImportError as e:
    print(f"❌ 導入失敗: {e}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"❌ 測試失敗: {e}")
    import traceback
    traceback.print_exc()