#!/usr/bin/env python3
"""
檢查完整的日報內容，看是否有遺漏的工作表
"""

import sqlite3
import json

def check_full_daily_report():
    """檢查完整的日報內容"""
    db_path = "excel_reports.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔍 檢查完整的日報內容...")
        print("=" * 50)
        
        # 查詢 ID 125 的完整記錄
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date, 
                   raw_data, cell_data, analysis_result
            FROM supervision_reports 
            WHERE id = 125
        """)
        
        report = cursor.fetchone()
        
        if report:
            report_id, filename, supervision_type, report_date, raw_data, cell_data, analysis_result = report
            
            print(f"📄 報表 ID {report_id} 詳細內容:")
            print(f"  檔案: {filename}")
            print(f"  類型: {supervision_type}")
            print(f"  報表日期: {report_date}")
            
            # 解析 raw_data
            print(f"\n📊 Raw Data 內容:")
            if raw_data:
                try:
                    raw_data_obj = json.loads(raw_data)
                    print(f"  類型: {type(raw_data_obj)}")
                    
                    if isinstance(raw_data_obj, dict):
                        print(f"  鍵值: {list(raw_data_obj.keys())}")
                        
                        # 檢查是否有工作表資訊
                        if 'sheet_name' in raw_data_obj:
                            print(f"  工作表名稱: {raw_data_obj['sheet_name']}")
                        
                        if 'dimensions' in raw_data_obj:
                            print(f"  維度: {raw_data_obj['dimensions']}")
                        
                        # 顯示部分內容
                        print(f"  內容預覽: {str(raw_data_obj)[:200]}...")
                    
                except Exception as e:
                    print(f"  解析失敗: {str(e)}")
                    print(f"  原始內容: {raw_data[:200]}...")
            else:
                print("  ❌ 沒有 raw_data")
            
            # 解析 cell_data
            print(f"\n📋 Cell Data 內容:")
            if cell_data:
                try:
                    cell_data_obj = json.loads(cell_data)
                    print(f"  類型: {type(cell_data_obj)}")
                    
                    if isinstance(cell_data_obj, dict):
                        print(f"  鍵值: {list(cell_data_obj.keys())}")
                        print(f"  內容預覽: {str(cell_data_obj)[:200]}...")
                    
                except Exception as e:
                    print(f"  解析失敗: {str(e)}")
                    print(f"  原始內容: {cell_data[:200]}...")
            else:
                print("  ❌ 沒有 cell_data")
            
            # 解析 analysis_result
            print(f"\n🔍 Analysis Result 內容:")
            if analysis_result:
                try:
                    analysis_obj = json.loads(analysis_result)
                    print(f"  類型: {type(analysis_obj)}")
                    
                    if isinstance(analysis_obj, dict):
                        print(f"  鍵值: {list(analysis_obj.keys())}")
                        
                        # 檢查工作表分析
                        if 'sheets_analysis' in analysis_obj:
                            sheets = analysis_obj['sheets_analysis']
                            print(f"  工作表分析: {len(sheets)} 個工作表")
                            for i, sheet in enumerate(sheets):
                                if isinstance(sheet, dict):
                                    sheet_name = sheet.get('sheet_name', f'工作表{i+1}')
                                    print(f"    {i+1}. {sheet_name}")
                                    if 'dimensions' in sheet:
                                        print(f"       維度: {sheet['dimensions']}")
                        
                        # 檢查檔案資訊
                        if 'file_info' in analysis_obj:
                            file_info = analysis_obj['file_info']
                            print(f"  檔案資訊: {file_info}")
                        
                        # 顯示部分內容
                        print(f"  內容預覽: {str(analysis_obj)[:300]}...")
                    
                except Exception as e:
                    print(f"  解析失敗: {str(e)}")
                    print(f"  原始內容: {analysis_result[:200]}...")
            else:
                print("  ❌ 沒有 analysis_result")
        
        else:
            print("❌ 沒有找到 ID 125 的記錄")
        
        # 檢查是否有其他相關記錄
        print(f"\n🔍 檢查其他可能包含 2023-11-23 的記錄:")
        cursor.execute("""
            SELECT id, filename, supervision_type, report_date
            FROM supervision_reports 
            WHERE filename LIKE '%2023-11%' 
            ORDER BY id
        """)
        
        related_reports = cursor.fetchall()
        
        if related_reports:
            print(f"  找到 {len(related_reports)} 個相關記錄:")
            for report in related_reports:
                print(f"    ID: {report[0]} - {report[1]} ({report[3]})")
        else:
            print("  ❌ 沒有找到其他相關記錄")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 檢查失敗: {str(e)}")

if __name__ == '__main__':
    check_full_daily_report()