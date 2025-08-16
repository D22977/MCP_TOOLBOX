#!/usr/bin/env python3
"""
資料庫狀態檢查工具
使用既有的資料庫管理器檢查資料庫狀態
"""

import sys
import os
sys.path.append('excel_report_converter/src')

from database.database_manager import DatabaseManager

def check_database_status():
    """檢查資料庫狀態"""
    print("🔍 正在檢查資料庫狀態...")
    
    try:
        # 使用既有的資料庫管理器
        db_manager = DatabaseManager("excel_report_converter/excel_reports.db")
        
        # 檢查資料庫連接
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        
        # 獲取所有表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📊 資料庫表格數量: {len(tables)}")
        print("📋 表格列表:")
        
        total_records = 0
        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            total_records += count
            print(f"  - {table_name}: {count} 筆記錄")
        
        print(f"\n📈 總記錄數: {total_records}")
        
        # 檢查關鍵表格
        key_tables = ['supervision_data', 'construction_data', 'template_definitions']
        print("\n🎯 關鍵表格狀態:")
        
        for table in key_tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                status = "✅ 有資料" if count > 0 else "❌ 空的"
                print(f"  - {table}: {count} 筆 {status}")
            except Exception as e:
                print(f"  - {table}: ❌ 不存在或錯誤 ({str(e)})")
        
        conn.close()
        
        # 判斷資料庫狀態
        if total_records == 0:
            print("\n⚠️ 資料庫是空的！需要載入資料。")
            return False
        else:
            print(f"\n✅ 資料庫有資料，總共 {total_records} 筆記錄。")
            return True
            
    except Exception as e:
        print(f"❌ 檢查資料庫時發生錯誤: {str(e)}")
        return False

if __name__ == "__main__":
    check_database_status()