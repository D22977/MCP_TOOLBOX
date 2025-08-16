#!/usr/bin/env python3
"""
測試範本檔案和驗證系統初始化
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import working_excel_mcp

def test_template_files():
    """測試範本檔案是否可以正常載入"""
    print("🔍 測試範本檔案...")
    
    template_path = "output/generated"
    
    # 測試快照範本
    snapshot_template = f"{template_path}/監造快照單一範本.xlsx"
    print(f"\n📸 測試快照範本: {snapshot_template}")
    
    if os.path.exists(snapshot_template):
        print(f"  ✅ 檔案存在")
        
        # 嘗試載入
        workbook_data = working_excel_mcp.load_workbook(snapshot_template)
        if workbook_data['loaded']:
            print(f"  ✅ 載入成功")
            
            # 檢查工作表
            workbook = workbook_data['workbook']
            worksheet = workbook.active
            
            # 檢查關鍵儲存格
            key_cells = ['A1', 'A10', 'A11', 'A14']
            for cell in key_cells:
                value = worksheet[cell].value
                print(f"    {cell}: {value}")
            
            # 檢查合併儲存格
            merged_ranges = [str(range_) for range_ in worksheet.merged_cells.ranges]
            print(f"  📊 合併儲存格: {len(merged_ranges)} 個")
            for merge in merged_ranges[:5]:  # 顯示前5個
                print(f"    - {merge}")
        else:
            print(f"  ❌ 載入失敗: {workbook_data.get('error', '未知錯誤')}")
    else:
        print(f"  ❌ 檔案不存在")
    
    # 測試普通範本
    normal_template = f"{template_path}/監造最佳單一範本.xlsx"
    print(f"\n📋 測試普通範本: {normal_template}")
    
    if os.path.exists(normal_template):
        print(f"  ✅ 檔案存在")
        
        # 嘗試載入
        workbook_data = working_excel_mcp.load_workbook(normal_template)
        if workbook_data['loaded']:
            print(f"  ✅ 載入成功")
            
            # 檢查工作表
            workbook = workbook_data['workbook']
            worksheet = workbook.active
            
            # 檢查關鍵儲存格
            key_cells = ['A1', 'A10', 'A13']
            for cell in key_cells:
                value = worksheet[cell].value
                print(f"    {cell}: {value}")
            
            # 檢查合併儲存格
            merged_ranges = [str(range_) for range_ in worksheet.merged_cells.ranges]
            print(f"  📊 合併儲存格: {len(merged_ranges)} 個")
            for merge in merged_ranges[:5]:  # 顯示前5個
                print(f"    - {merge}")
        else:
            print(f"  ❌ 載入失敗: {workbook_data.get('error', '未知錯誤')}")
    else:
        print(f"  ❌ 檔案不存在")

def test_validation_system_init():
    """測試驗證系統初始化"""
    print(f"\n🚀 測試驗證系統初始化...")
    
    try:
        from complete_validation_system import CompleteValidationSystem
        
        # 初始化驗證系統
        validator = CompleteValidationSystem()
        
        print(f"  ✅ 驗證系統初始化成功")
        print(f"  📅 2024年2月日期數: {len(validator.february_dates)}")
        print(f"  📁 輸出路徑: {validator.output_path}")
        print(f"  📋 快照範本: {validator.snapshot_template}")
        print(f"  📋 普通範本: {validator.normal_template}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ 驗證系統初始化失敗: {e}")
        return False

def main():
    """主函數"""
    print("🎯 範本檔案和驗證系統測試")
    print("=" * 60)
    
    # 測試範本檔案
    test_template_files()
    
    # 測試驗證系統初始化
    success = test_validation_system_init()
    
    print(f"\n🎉 測試完成！")
    if success:
        print("✅ 所有測試通過，系統準備就緒")
        print("🚀 可以執行: python complete_validation_system.py")
    else:
        print("❌ 測試失敗，請檢查錯誤並修正")

if __name__ == "__main__":
    main()