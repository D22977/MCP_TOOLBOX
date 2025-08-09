#!/usr/bin/env python3
"""
驗證異常日期的營造與監造報表格式
重點：2023-11-23 已知異常日期
"""

import sys
import pandas as pd
import os
sys.path.append('src')

from supervision_report_processor_v2 import SupervisionReportProcessorV2

def verify_anomaly_date():
    """驗證異常日期 2023-11-23"""
    
    print("🔍 驗證異常日期 2023-11-23")
    print("=" * 60)
    
    # 已知的異常日期
    anomaly_date = "2023-11-23"
    
    # 檔案路徑
    supervision_file = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    construction_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    print(f"🎯 目標日期: {anomaly_date}")
    print(f"📋 監造檔案: {supervision_file}")
    print(f"🏗️ 營造檔案: {construction_file}")
    
    # 分析監造報表的異常日期
    print(f"\n📋 分析監造報表 {anomaly_date}...")
    supervision_analysis = analyze_specific_date(supervision_file, anomaly_date, "監造")
    
    # 分析營造報表的對應日期（可能不是同一天）
    print(f"\n🏗️ 分析營造報表對應日期...")
    construction_analysis = find_and_analyze_construction_date(construction_file, anomaly_date)
    
    # 比較格式差異
    print(f"\n🔍 格式差異比較...")
    compare_format_differences(supervision_analysis, construction_analysis, anomaly_date)
    
    # 重新處理並驗證快照
    print(f"\n📸 重新處理並驗證快照...")
    verify_snapshot_creation(supervision_file, anomaly_date)

def analyze_specific_date(file_path: str, target_date: str, report_type: str) -> dict:
    """分析特定日期的報表格式"""
    
    if not os.path.exists(file_path):
        print(f"  ❌ 檔案不存在: {file_path}")
        return {}
    
    try:
        workbook = pd.ExcelFile(file_path)
        sheet_names = workbook.sheet_names
        
        # 尋找目標日期的工作表
        target_sheet = None
        for sheet_name in sheet_names:
            if target_date in sheet_name:
                target_sheet = sheet_name
                break
        
        if not target_sheet:
            print(f"  ❌ 找不到 {target_date} 的工作表")
            return {}
        
        print(f"  📄 找到工作表: {target_sheet}")
        
        # 讀取工作表
        df = pd.read_excel(file_path, sheet_name=target_sheet)
        
        # 分析格式
        analysis = {
            'file_path': file_path,
            'sheet_name': target_sheet,
            'report_type': report_type,
            'dimensions': {
                'rows': len(df),
                'columns': len(df.columns)
            },
            'structure_signature': create_structure_signature(df),
            'key_content': extract_key_content(df),
            'data_density': calculate_data_density(df),
            'anomaly_indicators': detect_anomaly_indicators(df, report_type)
        }
        
        print(f"  📊 大小: {analysis['dimensions']['rows']} 行 x {analysis['dimensions']['columns']} 列")
        print(f"  🔍 結構簽名: {analysis['structure_signature']}")
        print(f"  📈 資料密度: {analysis['data_density']:.2f}%")
        
        return analysis
        
    except Exception as e:
        print(f"  ❌ 分析失敗: {str(e)}")
        return {}

def find_and_analyze_construction_date(file_path: str, target_date: str) -> dict:
    """尋找並分析營造報表的對應日期"""
    
    if not os.path.exists(file_path):
        print(f"  ❌ 營造檔案不存在: {file_path}")
        return {}
    
    try:
        workbook = pd.ExcelFile(file_path)
        sheet_names = workbook.sheet_names
        
        print(f"  📋 營造報表工作表數量: {len(sheet_names)}")
        
        # 營造報表是2024年的，找一個相近的日期
        # 2023-11-23 對應 2024-02-23 (如果存在)
        alternative_dates = [
            "2024-02-23",  # 對應日期
            "2024-02-22",  # 前一天
            "2024-02-24",  # 後一天
            sheet_names[0] if sheet_names else None  # 第一個工作表
        ]
        
        target_sheet = None
        actual_date = None
        
        for date_candidate in alternative_dates:
            if not date_candidate:
                continue
                
            for sheet_name in sheet_names:
                if date_candidate in sheet_name:
                    target_sheet = sheet_name
                    actual_date = date_candidate
                    break
            
            if target_sheet:
                break
        
        if not target_sheet:
            # 使用第一個工作表作為代表
            target_sheet = sheet_names[0]
            actual_date = "first_available"
        
        print(f"  📄 使用工作表: {target_sheet}")
        print(f"  📅 實際日期: {actual_date}")
        
        # 分析格式
        df = pd.read_excel(file_path, sheet_name=target_sheet)
        
        analysis = {
            'file_path': file_path,
            'sheet_name': target_sheet,
            'actual_date': actual_date,
            'report_type': '營造',
            'dimensions': {
                'rows': len(df),
                'columns': len(df.columns)
            },
            'structure_signature': create_structure_signature(df),
            'key_content': extract_key_content(df),
            'data_density': calculate_data_density(df),
            'anomaly_indicators': detect_anomaly_indicators(df, '營造')
        }
        
        print(f"  📊 大小: {analysis['dimensions']['rows']} 行 x {analysis['dimensions']['columns']} 列")
        print(f"  🔍 結構簽名: {analysis['structure_signature']}")
        print(f"  📈 資料密度: {analysis['data_density']:.2f}%")
        
        return analysis
        
    except Exception as e:
        print(f"  ❌ 分析失敗: {str(e)}")
        return {}

def create_structure_signature(df: pd.DataFrame) -> str:
    """創建結構簽名"""
    signature_parts = []
    
    for idx in range(min(10, len(df))):
        row = df.iloc[idx]
        non_empty_count = sum(1 for val in row if pd.notna(val) and str(val).strip())
        signature_parts.append(str(non_empty_count))
    
    return "-".join(signature_parts)

def extract_key_content(df: pd.DataFrame) -> list:
    """提取關鍵內容"""
    key_content = []
    
    # 提取前5行的關鍵內容
    for idx in range(min(5, len(df))):
        row = df.iloc[idx]
        for val in row:
            if pd.notna(val):
                str_val = str(val).strip()
                if len(str_val) > 3 and ('報表' in str_val or '工程' in str_val or '日誌' in str_val):
                    key_content.append(str_val)
    
    return key_content[:10]  # 限制數量

def calculate_data_density(df: pd.DataFrame) -> float:
    """計算資料密度"""
    total_cells = len(df) * len(df.columns)
    if total_cells == 0:
        return 0.0
    
    non_empty_cells = 0
    for _, row in df.iterrows():
        for val in row:
            if pd.notna(val) and str(val).strip():
                non_empty_cells += 1
    
    return (non_empty_cells / total_cells) * 100

def detect_anomaly_indicators(df: pd.DataFrame, report_type: str) -> list:
    """檢測異常指標"""
    indicators = []
    
    # 大小異常
    rows, cols = len(df), len(df.columns)
    
    if report_type == "監造":
        if rows > 40 or rows < 25:
            indicators.append(f"行數異常: {rows} (標準34行)")
        if cols > 12 or cols < 8:
            indicators.append(f"列數異常: {cols} (標準10列)")
    elif report_type == "營造":
        if rows > 65 or rows < 45:
            indicators.append(f"行數異常: {rows} (標準55行)")
        if cols > 12 or cols < 8:
            indicators.append(f"列數異常: {cols} (標準10列)")
    
    # 資料密度異常
    density = calculate_data_density(df)
    if density < 20 or density > 80:
        indicators.append(f"資料密度異常: {density:.1f}%")
    
    return indicators

def compare_format_differences(supervision_analysis: dict, construction_analysis: dict, target_date: str):
    """比較格式差異"""
    
    if not supervision_analysis or not construction_analysis:
        print("  ❌ 無法比較，缺少分析資料")
        return
    
    print(f"  📊 {target_date} 格式差異分析:")
    
    # 大小比較
    sup_dims = supervision_analysis['dimensions']
    con_dims = construction_analysis['dimensions']
    
    print(f"    監造報表: {sup_dims['rows']}行 x {sup_dims['columns']}列")
    print(f"    營造報表: {con_dims['rows']}行 x {con_dims['columns']}列")
    print(f"    大小差異: {abs(sup_dims['rows'] - con_dims['rows'])}行, {abs(sup_dims['columns'] - con_dims['columns'])}列")
    
    # 結構簽名比較
    sup_sig = supervision_analysis['structure_signature']
    con_sig = construction_analysis['structure_signature']
    
    print(f"    監造結構簽名: {sup_sig}")
    print(f"    營造結構簽名: {con_sig}")
    print(f"    結構差異: {'顯著' if sup_sig != con_sig else '相似'}")
    
    # 異常指標
    sup_anomalies = supervision_analysis['anomaly_indicators']
    con_anomalies = construction_analysis['anomaly_indicators']
    
    if sup_anomalies:
        print(f"    監造異常: {', '.join(sup_anomalies)}")
    if con_anomalies:
        print(f"    營造異常: {', '.join(con_anomalies)}")
    
    # 判斷是否需要快照
    needs_snapshot = len(sup_anomalies) > 0 or len(con_anomalies) > 0
    print(f"    🎯 需要快照: {'是' if needs_snapshot else '否'}")

def verify_snapshot_creation(file_path: str, target_date: str):
    """驗證快照創建"""
    
    processor = SupervisionReportProcessorV2()
    
    print(f"  🔄 重新處理 {target_date}...")
    
    try:
        # 處理檔案
        result = processor.process_supervision_file(file_path)
        
        if result.get('success'):
            saved_records = result.get('saved_records', [])
            target_record = None
            
            for record in saved_records:
                if record.get('date') == target_date:
                    target_record = record
                    break
            
            if target_record:
                print(f"  ✅ 找到記錄: ID {target_record.get('id')}")
                
                # 檢查快照
                import sqlite3
                conn = sqlite3.connect("excel_reports.db")
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT id, file_name, sheet_name, report_type, created_at
                    FROM snapshot_log 
                    WHERE sheet_name LIKE ?
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (f"%{target_date}%",))
                
                snapshot = cursor.fetchone()
                
                if snapshot:
                    print(f"  📸 快照記錄: ID {snapshot[0]}")
                    print(f"    檔案: {snapshot[1]}")
                    print(f"    工作表: {snapshot[2]}")
                    print(f"    類型: {snapshot[3]}")
                    print(f"    建立時間: {snapshot[4]}")
                else:
                    print(f"  ❌ 沒有找到快照記錄")
                
                conn.close()
            else:
                print(f"  ❌ 沒有找到 {target_date} 的記錄")
        else:
            print(f"  ❌ 處理失敗: {result.get('error')}")
            
    except Exception as e:
        print(f"  ❌ 驗證失敗: {str(e)}")

if __name__ == '__main__':
    verify_anomaly_date()