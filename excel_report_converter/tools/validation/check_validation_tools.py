#!/usr/bin/env python3
"""
檢查驗證工具狀態
分析現有的驗證工具功能和可用性
"""

import os
import sys
import importlib.util
from datetime import datetime

def check_validation_tools():
    """檢查所有驗證工具的狀態和功能"""
    
    print("🔍 檢查驗證工具狀態...")
    print(f"⏰ 檢查時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    validation_tools = [
        {
            "name": "格式結構驗證器",
            "path": "excel_report_converter/src/validation/format_structure_validator.py",
            "class": "FormatStructureValidator",
            "description": "第一層驗證 - 基於資料庫中最常見的格式作為標準範本"
        },
        {
            "name": "變數設定驗證器", 
            "path": "excel_report_converter/src/validation/variable_settings_validator.py",
            "class": "VariableSettingsValidator",
            "description": "第二層驗證 - 驗證日期、天氣、數字、姓名等變數格式"
        },
        {
            "name": "固定內容驗證器",
            "path": "excel_report_converter/src/validation/fixed_content_validator.py", 
            "class": "FixedContentValidator",
            "description": "第三層驗證 - 驗證固定內容的一致性"
        },
        {
            "name": "快照比對驗證器",
            "path": "excel_report_converter/src/validation/snapshot_comparison_validator.py",
            "class": "SnapshotComparisonValidator", 
            "description": "第四層驗證 - 跨報表交叉驗證，建立監造營造報表配對機制"
        },
        {
            "name": "智能驗證系統",
            "path": "excel_report_converter/src/validation/intelligent_validation_system.py",
            "class": "IntelligentValidationSystem",
            "description": "整合所有驗證層的智能系統"
        },
        {
            "name": "監造驗證系統", 
            "path": "excel_report_converter/src/validation/supervision_validation_system.py",
            "class": "SupervisionValidationSystem",
            "description": "專門針對監造報表的驗證系統"
        }
    ]
    
    print(f"\n📋 發現 {len(validation_tools)} 個驗證工具:")
    
    working_tools = 0
    broken_tools = 0
    
    for i, tool in enumerate(validation_tools, 1):
        print(f"\n{i}. {tool['name']}")
        print(f"   📁 路徑: {tool['path']}")
        print(f"   📝 描述: {tool['description']}")
        
        # 檢查檔案是否存在
        if os.path.exists(tool['path']):
            print("   ✅ 檔案存在")
            
            # 嘗試載入模組
            try:
                spec = importlib.util.spec_from_file_location("validation_module", tool['path'])
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # 檢查類別是否存在
                if hasattr(module, tool['class']):
                    print(f"   ✅ 類別 {tool['class']} 可用")
                    
                    # 檢查主要方法
                    validator_class = getattr(module, tool['class'])
                    methods = [method for method in dir(validator_class) if not method.startswith('_')]
                    print(f"   🔧 可用方法: {len(methods)} 個")
                    
                    # 顯示主要方法
                    key_methods = [m for m in methods if 'validate' in m.lower()]
                    if key_methods:
                        print(f"   🎯 驗證方法: {', '.join(key_methods[:3])}")
                    
                    working_tools += 1
                else:
                    print(f"   ❌ 類別 {tool['class']} 不存在")
                    broken_tools += 1
                    
            except Exception as e:
                print(f"   ❌ 載入失敗: {str(e)}")
                broken_tools += 1
        else:
            print("   ❌ 檔案不存在")
            broken_tools += 1
    
    # 總結
    print(f"\n📊 驗證工具狀態總結:")
    print(f"   ✅ 正常工具: {working_tools} 個")
    print(f"   ❌ 問題工具: {broken_tools} 個")
    print(f"   📈 可用率: {(working_tools/(working_tools+broken_tools)*100):.1f}%")
    
    # 建議
    if broken_tools > 0:
        print(f"\n💡 建議:")
        print(f"   - 修復 {broken_tools} 個問題工具")
        print(f"   - 檢查依賴項目是否正確安裝")
        print(f"   - 確認模組路徑設定")
    else:
        print(f"\n🎉 所有驗證工具都正常運作！")
    
    return working_tools, broken_tools

if __name__ == "__main__":
    check_validation_tools()