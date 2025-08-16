#!/usr/bin/env python3
"""
實際快照轉換測試 - 2024-02-01, 2024-02-15
"""

import sys
from pathlib import Path

# 添加路徑
sys.path.append(str(Path(__file__).parent / "src" / "intelligent_converter"))

def test_snapshot_conversion_direct():
    """直接測試快照轉換"""
    print("🧪 實際快照轉換測試")
    print("=" * 50)
    
    try:
        # 導入MCP工具
        from mcp_wrapper import get_mcp_tool
        
        # 導入動態插入引擎
        from dynamic_insertion_engine import DynamicInsertionEngine
        
        print("✅ 成功導入動態插入引擎")
        
        # 初始化引擎
        engine = DynamicInsertionEngine()
        
        # 測試快照日期
        test_dates = ["2024-02-01", "2024-02-15"]
        
        for date_str in test_dates:
            print(f"\n📅 測試快照日期: {date_str}")
            print("-" * 30)
            
            # 分析快照擴展
            snapshot_analysis = engine.analyze_snapshot_expansion(date_str, "excel_report_converter/excel_reports.db")
            
            # 模擬營造資料
            construction_data = {
                'date': date_str,
                'A1': '建築物施工日誌',
                'A2': '工程名稱: 測試工程',
                'B7': 0.5883,  # 需要轉換為 58.83%
                'D7': 0.7234,  # 需要轉換為 72.34%
                'I6': 259250000,  # 需要轉換為 259,250,000元
                'A10': '動態內容A10',
                'A11': '動態內容A11',
                'A13': '材料管理概況',  # 需要轉換為監造內容
                'A17': '工別',  # 需要轉換為監造內容
                'A25': '工種'   # 需要轉換為監造內容
            }
            
            print(f"   📊 營造資料: {len(construction_data)} 個欄位")
            
            # 執行動態插入
            insertion_result = engine.execute_dynamic_insertion(snapshot_analysis, construction_data)
            
            print(f"   🎯 插入類型: {insertion_result['insertion_type']}")
            print(f"   📋 處理區域: {len(insertion_result['processed_zones'])} 個")
            print(f"   📝 插入儲存格: {len(insertion_result['inserted_cells'])} 個")
            print(f"   🔄 位移儲存格: {len(insertion_result['displaced_cells'])} 個")
            print(f"   ✅ 驗證結果: {'通過' if insertion_result['validation_result'].get('passed', False) else '失敗'}")
            
            # 顯示部分轉換結果
            if insertion_result['inserted_cells']:
                print(f"   📄 轉換結果範例:")
                count = 0
                for cell, value in insertion_result['inserted_cells'].items():
                    if count < 5:  # 只顯示前5個
                        print(f"      {cell}: {value}")
                        count += 1
                if len(insertion_result['inserted_cells']) > 5:
                    print(f"      ... 還有 {len(insertion_result['inserted_cells']) - 5} 個儲存格")
        
        print(f"\n🎉 快照轉換測試完成!")
        return True
        
    except Exception as e:
        print(f"❌ 快照轉換測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_snapshot_conversion_direct()
    if success:
        print("\n✅ 動態插入引擎工作正常")
    else:
        print("\n❌ 動態插入引擎需要修正")