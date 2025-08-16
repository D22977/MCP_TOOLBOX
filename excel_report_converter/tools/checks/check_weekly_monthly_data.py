#!/usr/bin/env python3
"""
使用現有工具檢查週報月報資料記錄情況
"""
import sys
sys.path.append('src')
from database.database_manager import DatabaseManager
import sqlite3

def check_weekly_monthly_data():
    """檢查週報月報資料記錄情況"""
    print('📊 使用現有工具檢查週報月報資料')
    print('=' * 50)
    
    # 使用現有的資料庫管理器
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 檢查週報記錄
    print('\n🗓️ 週報記錄:')
    cursor.execute('SELECT COUNT(*) FROM supervision_reports WHERE supervision_type = "週報"')
    weekly_count = cursor.fetchone()[0]
    print(f'總數: {weekly_count} 個')
    
    cursor.execute('SELECT filename, report_date, supervision_type FROM supervision_reports WHERE supervision_type = "週報" ORDER BY report_date LIMIT 5')
    weekly_samples = cursor.fetchall()
    for filename, report_date, supervision_type in weekly_samples:
        print(f'  日期: {report_date} | 類型: {supervision_type}')
        print(f'  檔案: {filename[:50]}...')
    
    # 檢查月報記錄
    print('\n📅 月報記錄:')
    cursor.execute('SELECT COUNT(*) FROM supervision_reports WHERE supervision_type = "月報"')
    monthly_count = cursor.fetchone()[0]
    print(f'總數: {monthly_count} 個')
    
    cursor.execute('SELECT filename, report_date, supervision_type FROM supervision_reports WHERE supervision_type = "月報" ORDER BY report_date')
    monthly_samples = cursor.fetchall()
    for filename, report_date, supervision_type in monthly_samples:
        print(f'  日期: {report_date} | 類型: {supervision_type}')
        print(f'  檔案: {filename[:50]}...')
    
    # 檢查日期連結正確性
    print('\n🔗 日期連結檢查:')
    cursor.execute('''
        SELECT supervision_type, report_date, COUNT(*) 
        FROM supervision_reports 
        WHERE supervision_type IN ("週報", "月報") 
        GROUP BY supervision_type, report_date 
        ORDER BY report_date
    ''')
    date_links = cursor.fetchall()
    print(f'日期連結記錄: {len(date_links)} 個')
    for sup_type, report_date, count in date_links:
        print(f'  {sup_type} | {report_date} | {count} 筆記錄')
    
    # 檢查資料完整性
    print('\n✅ 資料完整性檢查:')
    cursor.execute('SELECT supervision_type, COUNT(*), MIN(report_date), MAX(report_date) FROM supervision_reports WHERE supervision_type IN ("週報", "月報") GROUP BY supervision_type')
    completeness = cursor.fetchall()
    for sup_type, count, min_date, max_date in completeness:
        print(f'  {sup_type}: {count} 個記錄, 日期範圍: {min_date} ~ {max_date}')
    
    conn.close()
    return {
        'weekly_count': weekly_count,
        'monthly_count': monthly_count,
        'date_links_count': len(date_links)
    }

if __name__ == '__main__':
    result = check_weekly_monthly_data()
    print(f'\n📊 檢查結果摘要: {result}')