#!/usr/bin/env python3
"""
清理重複記錄工具
基於檔案雜湊值去除重複記錄，保留最新的記錄
"""
import sys
import sqlite3
from datetime import datetime

sys.path.append('src')
from database.database_manager import DatabaseManager

def clean_duplicate_records():
    """清理重複記錄"""
    print('🧹 開始清理重複記錄...')
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 找出重複的雜湊值
    cursor.execute('''
        SELECT structure_hash, COUNT(*) as count
        FROM supervision_reports 
        GROUP BY structure_hash
        HAVING COUNT(*) > 1
        ORDER BY count DESC
    ''')
    duplicate_hashes = cursor.fetchall()
    
    print(f'📊 發現 {len(duplicate_hashes)} 個重複雜湊值')
    
    total_deleted = 0
    
    for structure_hash, count in duplicate_hashes:
        print(f'🔍 處理雜湊 {structure_hash[:16]}... ({count} 筆記錄)')
        
        # 獲取該雜湊值的所有記錄，按創建時間排序
        cursor.execute('''
            SELECT id, filename, created_at
            FROM supervision_reports 
            WHERE structure_hash = ?
            ORDER BY created_at DESC
        ''', (structure_hash,))
        
        records = cursor.fetchall()
        
        if len(records) > 1:
            # 保留最新的記錄，刪除其他的
            keep_record = records[0]
            delete_records = records[1:]
            
            print(f'  ✅ 保留: ID={keep_record[0]} ({keep_record[2]})')
            
            for record in delete_records:
                cursor.execute('DELETE FROM supervision_reports WHERE id = ?', (record[0],))
                print(f'  ❌ 刪除: ID={record[0]} ({record[2]})')
                total_deleted += 1
    
    # 提交變更
    conn.commit()
    conn.close()
    
    print(f'✅ 清理完成！共刪除 {total_deleted} 筆重複記錄')
    
    return total_deleted

def verify_cleanup():
    """驗證清理結果"""
    print('\n🔍 驗證清理結果...')
    
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 檢查是否還有重複雜湊值
    cursor.execute('''
        SELECT structure_hash, COUNT(*) as count
        FROM supervision_reports 
        GROUP BY structure_hash
        HAVING COUNT(*) > 1
    ''')
    remaining_duplicates = cursor.fetchall()
    
    # 統計總記錄數
    cursor.execute('SELECT COUNT(*) FROM supervision_reports')
    total_records = cursor.fetchone()[0]
    
    # 統計唯一檔案數
    cursor.execute('SELECT COUNT(DISTINCT filename) FROM supervision_reports')
    unique_files = cursor.fetchone()[0]
    
    conn.close()
    
    print(f'📊 清理後統計:')
    print(f'  總記錄數: {total_records}')
    print(f'  唯一檔案: {unique_files}')
    print(f'  剩餘重複雜湊: {len(remaining_duplicates)}')
    
    if len(remaining_duplicates) == 0:
        print('✅ 重複記錄清理成功！')
        return True
    else:
        print('⚠️ 仍有重複記錄存在')
        return False

def main():
    """主函數"""
    print('🧹 重複記錄清理工具')
    print('=' * 40)
    
    # 清理重複記錄
    deleted_count = clean_duplicate_records()
    
    # 驗證清理結果
    success = verify_cleanup()
    
    if success:
        print(f'\n🎉 重複記錄清理完成！刪除了 {deleted_count} 筆重複記錄')
    else:
        print(f'\n⚠️ 清理未完全成功，請檢查剩餘問題')
    
    return success

if __name__ == '__main__':
    main()