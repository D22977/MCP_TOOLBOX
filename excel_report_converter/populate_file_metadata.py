#!/usr/bin/env python3
"""
填充file_metadata表
從現有的report_data表中提取資料來填充file_metadata表
"""

import sqlite3
import os
from collections import defaultdict

def populate_file_metadata():
    """從report_data填充file_metadata表"""
    
    db_path = "excel_reports.db"
    
    print("🔄 填充file_metadata表...")
    print("=" * 50)
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # 檢查report_data表的結構
        cursor.execute("PRAGMA table_info(report_data)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"📋 report_data表欄位: {', '.join(columns)}")
        
        # 從report_data聚合檔案資訊
        cursor.execute("""
            SELECT 
                source_file_name,
                report_type,
                COUNT(*) as sheet_count,
                SUM(LENGTH(cell_data)) as estimated_cells,
                MIN(imported_at) as first_import,
                MAX(imported_at) as last_import
            FROM report_data 
            WHERE source_file_name IS NOT NULL
            GROUP BY source_file_name, report_type
        """)
        
        file_stats = cursor.fetchall()
        print(f"📊 找到 {len(file_stats)} 個檔案統計")
        
        # 填充file_metadata表
        inserted_count = 0
        
        for file_name, report_type, sheet_count, estimated_cells, first_import, last_import in file_stats:
            
            # 估算檔案大小（基於儲存格數量）
            estimated_size = estimated_cells * 50 if estimated_cells else 0
            
            # 構建檔案路徑
            file_path = f"file_convert/{file_name}"
            
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO file_metadata (
                        file_name, file_path, file_size, file_type, 
                        total_sheets, total_cells, report_type, report_date,
                        processing_status, validation_status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    file_name,
                    file_path,
                    estimated_size,
                    'xlsx',
                    sheet_count,
                    estimated_cells or 0,
                    report_type or 'unknown',
                    first_import,  # 使用第一次導入時間作為報表日期
                    'processed',
                    'not_validated',
                    first_import
                ))
                
                inserted_count += 1
                print(f"  ✅ {file_name}: {sheet_count} 工作表, {estimated_cells or 0} 儲存格")
                
            except Exception as e:
                print(f"  ❌ {file_name}: 插入失敗 - {e}")
        
        conn.commit()
        print(f"\n💾 成功插入 {inserted_count} 筆file_metadata記錄")
        
        # 驗證結果
        cursor.execute("SELECT COUNT(*) FROM file_metadata")
        total_count = cursor.fetchone()[0]
        print(f"📊 file_metadata表總記錄數: {total_count}")
        
        # 顯示報表類型統計
        cursor.execute("""
            SELECT report_type, COUNT(*) as count, 
                   AVG(total_sheets) as avg_sheets,
                   AVG(total_cells) as avg_cells
            FROM file_metadata 
            WHERE report_type IS NOT NULL 
            GROUP BY report_type
            ORDER BY count DESC
        """)
        
        type_stats = cursor.fetchall()
        if type_stats:
            print(f"\n📈 報表類型統計:")
            for report_type, count, avg_sheets, avg_cells in type_stats:
                print(f"  {report_type}: {count} 個檔案, 平均 {avg_sheets:.1f} 工作表, {avg_cells:.0f} 儲存格")

def update_report_types():
    """更新報表類型分類"""
    
    print(f"\n🔄 更新報表類型分類...")
    
    with sqlite3.connect("excel_reports.db") as conn:
        cursor = conn.cursor()
        
        # 基於檔案名稱更新報表類型
        updates = [
            ("監造日報", "監造.*日報"),
            ("營造日報", "營造.*日報"),
            ("監造週報", "監造.*週報"),
            ("營造週報", "營造.*週報"),
            ("監造月報", "監造.*月報"),
            ("營造月報", "營造.*月報")
        ]
        
        for report_type, pattern in updates:
            like_pattern = pattern.replace('.*', '%')
            cursor.execute(f"""
                UPDATE file_metadata 
                SET report_type = ? 
                WHERE file_name LIKE ?
            """, (report_type, f'%{like_pattern}%'))
            
            updated = cursor.rowcount
            if updated > 0:
                print(f"  ✅ 更新 {updated} 個檔案為 {report_type}")
        
        conn.commit()

if __name__ == '__main__':
    populate_file_metadata()
    update_report_types()