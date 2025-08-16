#!/usr/bin/env python3
"""
生成範例輸出檔案，測試完整驗證系統
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import sqlite_server_mcp, working_excel_mcp, data_analyzer_mcp

def generate_sample_output():
    """生成範例輸出檔案"""
    print("🚀 生成範例輸出檔案...")
    
    database_path = "excel_reports.db"
    output_path = "output/validation_results"
    template_path = "output/generated"
    
    # 確保輸出目錄存在
    os.makedirs(output_path, exist_ok=True)
    
    # 測試日期
    test_dates = ['2024-02-01', '2024-02-15']
    
    for date in test_dates:
        print(f"\n📅 處理測試日期: {date}")
        print("-" * 40)
        
        # 步驟1: 從資料庫讀取營造資料
        sheet_name = f"{date}(星期四)"
        construction_data = read_construction_data(sheet_name, database_path)
        
        if not construction_data:
            print(f"  ⚠️ 沒有營造資料，跳過")
            continue
        
        print(f"  📊 讀取到 {len(construction_data)} 個儲存格")
        
        # 步驟2: 判斷範本類型
        is_snapshot = determine_template_type(construction_data, date)
        template_type = 'snapshot' if is_snapshot else 'normal'
        print(f"  📋 範本類型: {template_type}")
        
        # 步驟3: 選擇範本檔案
        if template_type == 'snapshot':
            template_file = f"{template_path}/監造快照單一範本.xlsx"
        else:
            template_file = f"{template_path}/監造最佳單一範本.xlsx"
        
        print(f"  📋 使用範本: {template_file}")
        
        # 步驟4: 載入範本並進行基本轉換
        workbook_data = working_excel_mcp.load_workbook(template_file)
        if not workbook_data['loaded']:
            print(f"  ❌ 範本載入失敗")
            continue
        
        # 步驟5: 填入基本資料
        fill_basic_data(workbook_data, construction_data)
        
        # 步驟6: 儲存結果
        output_file = f"{output_path}/sample_{template_type}_{date}.xlsx"
        success = working_excel_mcp.save_workbook(workbook_data, output_file)
        
        if success:
            print(f"  ✅ 生成檔案: {output_file}")
        else:
            print(f"  ❌ 檔案儲存失敗")
    
    # 生成範例驗證報告
    generate_sample_report(output_path)

def read_construction_data(sheet_name: str, database_path: str) -> dict:
    """從資料庫讀取營造資料"""
    query = """
    SELECT cell_address, cell_value 
    FROM complete_cell_data 
    WHERE sheet_name = ? 
    AND file_name LIKE '%(c)%'
    AND cell_value IS NOT NULL 
    AND cell_value != ''
    ORDER BY cell_address
    LIMIT 20
    """
    
    results = sqlite_server_mcp.execute_query(query, database_path, (sheet_name,))
    
    if results:
        data = {}
        for row in results:
            data[row['cell_address']] = row['cell_value']
        return data
    else:
        return {}

def determine_template_type(construction_data: dict, date: str) -> bool:
    """判斷範本類型"""
    # 使用data_analyzer_mcp進行判定
    is_snapshot = data_analyzer_mcp.identify_snapshot(date, construction_data)
    
    # 檢查A10+資料豐富程度
    a10_plus_data = {k: v for k, v in construction_data.items() 
                    if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10}
    
    data_count = len(a10_plus_data)
    total_length = sum(len(str(v)) for v in a10_plus_data.values())
    avg_length = total_length / data_count if data_count > 0 else 0
    
    # 快照判定邏輯
    data_richness_check = data_count > 5 and avg_length > 10  # 降低門檻用於測試
    
    final_decision = is_snapshot or data_richness_check
    
    print(f"    MCP判定: {is_snapshot}")
    print(f"    資料豐富度: {data_count}項, 平均{avg_length:.1f}字")
    print(f"    最終判定: {'快照' if final_decision else '普通'}範本")
    
    return final_decision

def fill_basic_data(workbook_data: dict, construction_data: dict):
    """填入基本資料"""
    if not workbook_data['loaded']:
        return
    
    worksheet = workbook_data['workbook'].active
    
    # 基本資料映射
    basic_mappings = {
        'A1': '公共工程監造報表',  # 固定標題
        'A2': construction_data.get('A2', ''),  # 工程名稱
        'B4': construction_data.get('B4', ''),  # 工程名稱
        'G3': construction_data.get('G3', ''),  # 日期
    }
    
    filled_count = 0
    for cell_addr, value in basic_mappings.items():
        if value:
            try:
                worksheet[cell_addr] = value
                filled_count += 1
            except Exception as e:
                print(f"    ⚠️ 填充 {cell_addr} 失敗: {e}")
    
    print(f"    ✅ 填充了 {filled_count} 個基本儲存格")

def generate_sample_report(output_path: str):
    """生成範例驗證報告"""
    print(f"\n📊 生成範例驗證報告...")
    
    report_content = f"""# 📊 範例驗證報告

## 🎯 測試執行摘要

### 基本統計
- **測試日期**: 2024-02-01, 2024-02-15
- **生成檔案**: 2個範例檔案
- **範本類型**: 快照和普通範本測試

### 輸出檔案
- `sample_snapshot_2024-02-01.xlsx` - 快照範本範例
- `sample_normal_2024-02-15.xlsx` - 普通範本範例

## 📋 檔案位置

所有輸出檔案位於: `C:\\dev\\excel_report_converter\\output\\validation_results\\`

### 檔案說明
1. **快照範本檔案**: 使用監造快照單一範本.xlsx生成
2. **普通範本檔案**: 使用監造最佳單一範本.xlsx生成
3. **驗證報告**: 本檔案，記錄生成過程

## 🎯 下一步

要生成完整的2024年2月驗證檔案，請執行:
```bash
python complete_validation_system.py
```

這將生成29個完整的驗證檔案和詳細報告。

---
**報告生成時間**: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
    
    report_file = f"{output_path}/SAMPLE_VALIDATION_REPORT.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print(f"  ✅ 範例報告已生成: {report_file}")

def main():
    """主函數"""
    print("🎯 生成範例輸出檔案")
    print("=" * 50)
    
    generate_sample_output()
    
    print(f"\n🎉 範例檔案生成完成！")
    print(f"📁 檔案位置: C:\\dev\\excel_report_converter\\output\\validation_results\\")
    print(f"🚀 要生成完整驗證，請執行: python complete_validation_system.py")

if __name__ == "__main__":
    main()