#!/usr/bin/env python3
"""
更新資料庫中監造報表的類型分類
"""

import sys
sys.path.append('.')
sys.path.append('src')

from src.database.database_manager import DatabaseManager

def update_supervision_types():
    """更新監造報表類型"""
    db_manager = DatabaseManager()
    
    print("🔄 開始更新監造報表類型分類")
    print("=" * 50)
    
    try:
        import sqlite3
        conn = sqlite3.connect(db_manager.db_path)
        cursor = conn.cursor()
        
        # 查詢所有監造報表
        cursor.execute("SELECT id, filename FROM supervision_reports")
        reports = cursor.fetchall()
        
        updated_count = 0
        
        for report_id, filename in reports:
            # 重新判斷類型
            new_type = db_manager._determine_supervision_type(filename)
            
            # 更新資料庫
            cursor.execute(
                "UPDATE supervision_reports SET supervision_type = ? WHERE id = ?",
                (new_type, report_id)
            )
            
            print(f"📄 ID {report_id}: {filename[:50]}... -> {new_type}")
            updated_count += 1
        
        conn.commit()
        
        print(f"\n✅ 成功更新 {updated_count} 個監造報表的類型分類")
        
        # 顯示更新後的統計
        cursor.execute("""
            SELECT supervision_type, COUNT(*) 
            FROM supervision_reports 
            GROUP BY supervision_type
        """)
        
        type_stats = cursor.fetchall()
        
        print("\n📊 更新後的類型分布:")
        for report_type, count in type_stats:
            print(f"  {report_type}: {count} 個")
            
    except Exception as e:
        print(f"❌ 更新失敗: {str(e)}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    update_supervision_types()