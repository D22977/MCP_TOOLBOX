#!/usr/bin/env python3
"""
驗證重複記錄問題
檢查是否為重複讀取驗證的結果
"""
import sys
sys.path.append('src')
from database.database_manager import DatabaseManager
import sqlite3
import json

def validate_duplicate_records():
    """驗證重複記錄問題"""
    print('🔍 驗證重複記錄問題')
    print('=' * 50)
    
    # 使用現有的資料庫管理器
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 1. 找出有重複記錄的日期
    print('\n📊 重複記錄日期分析:')
    cursor.execute('''
        SELECT report_date, supervision_type, COUNT(*) as count
        FROM supervision_reports 
        WHERE supervision_type IN ("週報", "月報")
        GROUP BY report_date, supervision_type
        HAVING COUNT(*) > 1
        ORDER BY count DESC, report_date
    ''')
    duplicate_dates = cursor.fetchall()
    
    print(f'發現 {len(duplicate_dates)} 個日期有重複記錄:')
    for report_date, supervision_type, count in duplicate_dates:
        print(f'  {report_date} | {supervision_type} | {count} 筆記錄')
    
    # 2. 詳細分析重複記錄
    print('\n🔍 重複記錄詳細分析:')
    for report_date, supervision_type, count in duplicate_dates[:3]:  # 只分析前3個
        print(f'\n--- {report_date} {supervision_type} ({count}筆) ---')
        
        cursor.execute('''
            SELECT id, filename, file_path, file_size, structure_hash, created_at
            FROM supervision_reports 
            WHERE report_date = ? AND supervision_type = ?
            ORDER BY created_at
        ''', (report_date, supervision_type))
        
        records = cursor.fetchall()
        for i, (record_id, filename, file_path, file_size, structure_hash, created_at) in enumerate(records, 1):
            print(f'  記錄{i}: ID={record_id}')
            print(f'    檔案: {filename[:60]}...')
            print(f'    路徑: {file_path[:60]}...')
            print(f'    大小: {file_size} bytes')
            print(f'    雜湊: {structure_hash[:16]}...')
            print(f'    建立: {created_at}')
    
    # 3. 檢查檔案雜湊值相同性
    print('\n🔐 檔案雜湊值分析:')
    cursor.execute('''
        SELECT structure_hash, COUNT(*) as count
        FROM supervision_reports 
        WHERE supervision_type IN ("週報", "月報")
        GROUP BY structure_hash
        HAVING COUNT(*) > 1
        ORDER BY count DESC
    ''')
    duplicate_hashes = cursor.fetchall()
    
    print(f'發現 {len(duplicate_hashes)} 個相同雜湊值:')
    for structure_hash, count in duplicate_hashes[:5]:  # 只顯示前5個
        print(f'  雜湊: {structure_hash[:16]}... | {count} 筆記錄')
        
        # 顯示這些記錄的詳細資訊
        cursor.execute('''
            SELECT report_date, supervision_type, filename
            FROM supervision_reports 
            WHERE structure_hash = ?
            ORDER BY report_date
        ''', (structure_hash,))
        
        hash_records = cursor.fetchall()
        for report_date, supervision_type, filename in hash_records:
            print(f'    {report_date} | {supervision_type} | {filename[:40]}...')
    
    # 4. 檢查檔案名稱相同性
    print('\n📁 檔案名稱重複分析:')
    cursor.execute('''
        SELECT filename, COUNT(*) as count
        FROM supervision_reports 
        WHERE supervision_type IN ("週報", "月報")
        GROUP BY filename
        HAVING COUNT(*) > 1
        ORDER BY count DESC
    ''')
    duplicate_filenames = cursor.fetchall()
    
    print(f'發現 {len(duplicate_filenames)} 個重複檔案名稱:')
    for filename, count in duplicate_filenames[:5]:  # 只顯示前5個
        print(f'  檔案: {filename[:50]}... | {count} 筆記錄')
        
        # 顯示這些記錄的日期分布
        cursor.execute('''
            SELECT report_date, supervision_type, created_at
            FROM supervision_reports 
            WHERE filename = ?
            ORDER BY created_at
        ''', (filename,))
        
        filename_records = cursor.fetchall()
        for report_date, supervision_type, created_at in filename_records:
            print(f'    {report_date} | {supervision_type} | {created_at}')
    
    # 5. 生成驗證報告
    print('\n📋 驗證報告摘要:')
    
    # 總記錄數
    cursor.execute('SELECT COUNT(*) FROM supervision_reports WHERE supervision_type IN ("週報", "月報")')
    total_records = cursor.fetchone()[0]
    
    # 唯一檔案數
    cursor.execute('SELECT COUNT(DISTINCT filename) FROM supervision_reports WHERE supervision_type IN ("週報", "月報")')
    unique_files = cursor.fetchone()[0]
    
    # 唯一雜湊數
    cursor.execute('SELECT COUNT(DISTINCT structure_hash) FROM supervision_reports WHERE supervision_type IN ("週報", "月報")')
    unique_hashes = cursor.fetchone()[0]
    
    print(f'  總記錄數: {total_records}')
    print(f'  唯一檔案: {unique_files}')
    print(f'  唯一雜湊: {unique_hashes}')
    print(f'  重複日期: {len(duplicate_dates)}')
    print(f'  重複雜湊: {len(duplicate_hashes)}')
    print(f'  重複檔名: {len(duplicate_filenames)}')
    
    # 判斷重複原因
    print('\n🎯 重複原因分析:')
    if len(duplicate_hashes) > 0:
        print('  ✅ 發現相同雜湊值 → 可能是重複讀取相同檔案')
    if len(duplicate_filenames) > 0:
        print('  ✅ 發現相同檔案名稱 → 可能是重複處理相同檔案')
    if total_records > unique_files:
        print('  ✅ 記錄數 > 唯一檔案數 → 確認有重複處理')
    
    conn.close()
    
    return {
        'total_records': total_records,
        'unique_files': unique_files,
        'unique_hashes': unique_hashes,
        'duplicate_dates': len(duplicate_dates),
        'duplicate_hashes': len(duplicate_hashes),
        'duplicate_filenames': len(duplicate_filenames)
    }

if __name__ == '__main__':
    result = validate_duplicate_records()
    print(f'\n📊 驗證結果: {result}')