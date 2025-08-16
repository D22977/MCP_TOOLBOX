#!/usr/bin/env python3
"""
檢查資料庫表結構和資料
"""
import sqlite3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.database.database_manager import DatabaseManager

def check_database_structure():
    """檢查資料庫結構和資料"""
    print('📊 檢查資料庫結構和資料')
    print('=' * 50)
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 檢查所有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print('📋 資料庫中的表:')
    for table in tables:
        print(f'  - {table[0]}')
    
    print()
    
    # 檢查每個表的記錄數和結構
    for table in tables:
        table_name = table[0]
        print(f'📊 表: {table_name}')
        
        # 獲取表結構
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print(f'  欄位數: {len(columns)}')
        for col in columns[:5]:  # 只顯示前5個欄位
            print(f'    - {col[1]} ({col[2]})')
        if len(columns) > 5:
            print(f'    ... 還有 {len(columns) - 5} 個欄位')
        
        # 獲取記錄數
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f'  記錄數: {count}')
        
        # 如果有記錄，顯示一些樣本
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
            samples = cursor.fetchall()
            print(f'  樣本記錄:')
            for i, sample in enumerate(samples, 1):
                print(f'    記錄{i}: {str(sample)[:100]}...')
        
        print()
    
    conn.close()

def check_construction_reports():
    """專門檢查營造報表資料"""
    print('🏗️ 檢查營造報表資料')
    print('=' * 30)
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 檢查 report_data 表
    try:
        cursor.execute("SELECT COUNT(*) FROM report_data")
        total_count = cursor.fetchone()[0]
        print(f'📊 report_data 表總記錄數: {total_count}')
        
        if total_count > 0:
            # 檢查報表類型分布
            cursor.execute("SELECT report_type, COUNT(*) FROM report_data GROUP BY report_type")
            types = cursor.fetchall()
            print('📋 報表類型分布:')
            for report_type, count in types:
                print(f'  {report_type}: {count} 個')
            
            # 檢查日期範圍
            cursor.execute("SELECT MIN(fill_date), MAX(fill_date) FROM report_data WHERE fill_date IS NOT NULL")
            date_range = cursor.fetchone()
            if date_range[0]:
                print(f'📅 日期範圍: {date_range[0]} ~ {date_range[1]}')
            
            # 檢查最近的幾筆記錄
            cursor.execute("SELECT id, source_file_name, report_type, fill_date FROM report_data ORDER BY id DESC LIMIT 3")
            recent = cursor.fetchall()
            print('📋 最近的記錄:')
            for record in recent:
                print(f'  ID={record[0]}: {record[1][:40]}... ({record[2]}, {record[3]})')
        
    except Exception as e:
        print(f'❌ 檢查 report_data 表失敗: {e}')
    
    conn.close()

def check_supervision_reports():
    """檢查監造報表資料"""
    print('👷 檢查監造報表資料')
    print('=' * 30)
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) FROM supervision_reports")
        total_count = cursor.fetchone()[0]
        print(f'📊 supervision_reports 表總記錄數: {total_count}')
        
        if total_count > 0:
            # 檢查類型分布
            cursor.execute("SELECT supervision_type, COUNT(*) FROM supervision_reports GROUP BY supervision_type")
            types = cursor.fetchall()
            print('📋 監造報表類型分布:')
            for sup_type, count in types:
                print(f'  {sup_type}: {count} 個')
            
            # 檢查日期範圍
            cursor.execute("SELECT MIN(report_date), MAX(report_date) FROM supervision_reports WHERE report_date IS NOT NULL")
            date_range = cursor.fetchone()
            if date_range[0]:
                print(f'📅 日期範圍: {date_range[0]} ~ {date_range[1]}')
        
    except Exception as e:
        print(f'❌ 檢查 supervision_reports 表失敗: {e}')
    
    conn.close()

def find_common_dates():
    """查找相同日期的記錄"""
    print('🔍 查找相同日期的監造和營造報表')
    print('=' * 40)
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    try:
        # 查找有監造報表的日期
        cursor.execute("SELECT DISTINCT report_date FROM supervision_reports WHERE report_date IS NOT NULL ORDER BY report_date")
        supervision_dates = [row[0] for row in cursor.fetchall()]
        print(f'📊 有監造報表的日期: {len(supervision_dates)} 個')
        
        # 查找有營造報表的日期
        cursor.execute("SELECT DISTINCT fill_date FROM report_data WHERE fill_date IS NOT NULL ORDER BY fill_date")
        construction_dates = [row[0] for row in cursor.fetchall()]
        print(f'📊 有營造報表的日期: {len(construction_dates)} 個')
        
        # 找出相同的日期
        common_dates = set(supervision_dates) & set(construction_dates)
        print(f'📊 相同日期: {len(common_dates)} 個')
        
        if common_dates:
            print('📅 相同日期列表:')
            for date in sorted(common_dates)[:10]:  # 只顯示前10個
                cursor.execute("SELECT COUNT(*) FROM supervision_reports WHERE report_date = ?", (date,))
                sup_count = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM report_data WHERE fill_date = ?", (date,))
                con_count = cursor.fetchone()[0]
                print(f'  {date}: 監造={sup_count}, 營造={con_count}')
            
            if len(common_dates) > 10:
                print(f'  ... 還有 {len(common_dates) - 10} 個相同日期')
        else:
            print('⚠️ 沒有找到相同日期的記錄')
            
            # 顯示一些樣本日期進行比較
            print('\n📅 監造報表樣本日期:')
            for date in supervision_dates[:5]:
                print(f'  {date}')
            
            print('\n📅 營造報表樣本日期:')
            for date in construction_dates[:5]:
                print(f'  {date}')
    
    except Exception as e:
        print(f'❌ 查找相同日期失敗: {e}')
    
    conn.close()

def main():
    """主函數"""
    check_database_structure()
    print()
    check_supervision_reports()
    print()
    check_construction_reports()
    print()
    find_common_dates()

if __name__ == '__main__':
    main()