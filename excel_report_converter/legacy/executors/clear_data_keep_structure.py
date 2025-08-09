#!/usr/bin/env python3
"""
清空資料保留結構
"""

import sqlite3
import os

def clear_data_keep_structure():
    """清空資料但保留資料庫結構"""
    
    db_path = "excel_reports.db"
    
    if not os.path.exists(db_path):
        print("❌ 資料庫檔案不存在")
        return
    
    print("🧹 清空資料保留結構...")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 獲取所有表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print(f"📋 找到 {len(tables)} 個表格:")
        
        # 清空每個表格的資料
        for table in tables:
            table_name = table[0]
            
            # 檢查記錄數
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count_before = cursor.fetchone()[0]
            
            # 清空資料
            cursor.execute(f"DELETE FROM {table_name}")
            
            # 重置自增ID
            cursor.execute(f"DELETE FROM sqlite_sequence WHERE name='{table_name}'")
            
            print(f"  🗑️ {table_name}: 清空 {count_before} 筆記錄")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ 資料清空完成，結構保留")
        
        # 驗證結構保留
        verify_structure()
        
    except Exception as e:
        print(f"❌ 清空失敗: {str(e)}")

def verify_structure():
    """驗證結構保留"""
    
    print(f"\n🔍 驗證結構保留...")
    
    try:
        conn = sqlite3.connect("excel_reports.db")
        cursor = conn.cursor()
        
        # 檢查表格結構
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            
            # 檢查表格結構
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            # 檢查記錄數
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            
            print(f"  📋 {table_name}: {len(columns)} 欄位, {count} 筆記錄")
        
        conn.close()
        print(f"✅ 結構驗證完成")
        
    except Exception as e:
        print(f"❌ 驗證失敗: {str(e)}")

if __name__ == '__main__':
    clear_data_keep_structure()