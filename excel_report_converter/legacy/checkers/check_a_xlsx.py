#!/usr/bin/env python3
"""
檢查 A.xlsx 檔案的詳細資訊
"""

import sys
import sqlite3
sys.path.append('.')
sys.path.append('src')

from src.database.database_manager import DatabaseManager

def check_a_xlsx():
    """檢查 A.xlsx 檔案"""
    db_manager = DatabaseManager()
    conn = sqlite3.connect(db_manager.db_path)
    cursor = conn.cursor()
    
    # 查詢 A.xlsx 的完整資訊
    cursor.execute('SELECT id, filename, file_path FROM supervision_reports WHERE filename = "A.xlsx"')
    result = cursor.fetchone()
    
    if result:
        file_id, filename, file_path = result
        print(f'ID: {file_id}')
        print(f'檔案名稱: {filename}')
        print(f'檔案路徑: {file_path}')
        
        # 測試用完整路徑重新分類
        new_type = db_manager._determine_supervision_type(file_path)
        print(f'用完整路徑重新分類: {new_type}')
        
        # 手動更新這個檔案的類型
        if new_type != '未知':
            cursor.execute('UPDATE supervision_reports SET supervision_type = ? WHERE id = ?', (new_type, file_id))
            conn.commit()
            print(f'✅ 已更新 A.xlsx 的類型為: {new_type}')
    else:
        print('找不到 A.xlsx')
    
    conn.close()

if __name__ == '__main__':
    check_a_xlsx()