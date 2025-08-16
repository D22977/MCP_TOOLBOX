#!/usr/bin/env python3
"""
簡單資料庫檢查工具
直接檢查資料庫狀態，不依賴其他模組
"""

import sqlite3
import os

def simple_db_check():
    """簡單檢查資料庫狀態"""
    db_path = "excel_report_converter/excel_reports.db"
    
    print("🔍 正在檢查資料庫狀態...")
    
    if not os.path.exists(db_path):
        print("❌ 資料庫檔案不存在！")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 獲取所有表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📊 資料庫表格數量: {len(tables)}")
        
        if len(tables) == 0:
            print("❌ 資料庫中沒有表格！")
            conn.close()
            return False
        
        print("📋 表格列表:")
        total_records = 0
        
        for table in tables:
            table_name = table[0]
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                total_records += count
                status = "✅" if count > 0 else "❌"
                print(f"  {status} {table_name}: {count} 筆記錄")
            except Exception as e:
                print(f"  ❌ {table_name}: 錯誤 - {str(e)}")
        
        print(f"\n📈 總記錄數: {total_records}")
        
        conn.close()
        
        if total_records == 0:
            print("\n⚠️ 資料庫是空的！所有表格都沒有資料。")
            return False
        else:
            print(f"\n✅ 資料庫有資料，總共 {total_records} 筆記錄。")
            return True
            
    except Exception as e:
        print(f"❌ 檢查資料庫時發生錯誤: {str(e)}")
        return False

if __name__ == "__main__":
    simple_db_check()