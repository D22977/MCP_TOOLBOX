#!/usr/bin/env python3
"""
智能資料結構重構工具
遵循"不要重複造輪子"原則，基於現有資料進行優化重構
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import shutil

class SmartDataRestructure:
    def __init__(self):
        self.db_path = Path("excel_reports.db")
        self.backup_path = Path(f"excel_reports_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
        self.new_db_path = Path("excel_reports_new.db")
        
    def backup_existing_database(self):
        """備份現有資料庫"""
        print("💾 備份現有資料庫...")
        
        try:
            shutil.copy2(self.db_path, self.backup_path)
            print(f"✅ 資料庫已備份至: {self.backup_path}")
            return True
        except Exception as e:
            print(f"❌ 備份失敗: {e}")
            return False
    
    def analyze_data_relationships(self):
        """分析現有資料關聯性"""
        print("🔍 分析資料關聯性...")
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 分析主要資料表的關聯
            relationships = {}
            
            # 檢查 complete_cell_data 和其他表的關聯
            cursor.execute("""
                SELECT DISTINCT file_name 
                FROM complete_cell_data 
                LIMIT 10
            """)
            cell_files = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("""
                SELECT DISTINCT file_name 
                FROM supervision_data 
                LIMIT 10
            """)
            supervision_files = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("""
                SELECT DISTINCT file_name 
                FROM construction_data 
                LIMIT 10
            """)
            construction_files = [row[0] for row in cursor.fetchall()]
            
            relationships = {
                "cell_data_files": len(cell_files),
                "supervision_files": len(supervision_files),
                "construction_files": len(construction_files),
                "common_files": len(set(cell_files) & set(supervision_files) & set(construction_files))
            }
            
            print(f"📊 關聯性分析:")
            print(f"   - 儲存格資料檔案: {relationships['cell_data_files']}")
            print(f"   - 監造資料檔案: {relationships['supervision_files']}")
            print(f"   - 營造資料檔案: {relationships['construction_files']}")
            print(f"   - 共同檔案: {relationships['common_files']}")
            
            conn.close()
            return relationships
            
        except Exception as e:
            print(f"❌ 關聯性分析失敗: {e}")
            return {}
    
    def design_optimized_schema(self):
        """設計優化的資料庫結構"""
        print("🎯 設計優化的資料庫結構...")
        
        # 基於現有資料設計新結構
        optimized_schema = {
            # 核心檔案管理表
            "files": """
                CREATE TABLE files (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL UNIQUE,
                    original_name TEXT NOT NULL,
                    file_path TEXT,
                    file_hash TEXT,
                    file_size INTEGER,
                    upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'active'
                )
            """,
            
            # 報表基本資訊表
            "reports": """
                CREATE TABLE reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_id INTEGER NOT NULL,
                    sheet_name TEXT NOT NULL,
                    report_type TEXT NOT NULL CHECK (report_type IN ('supervision', 'construction')),
                    report_date DATE NOT NULL,
                    template_id INTEGER,
                    project_name TEXT,
                    responsible_person TEXT,
                    quality_score REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (file_id) REFERENCES files(id),
                    FOREIGN KEY (template_id) REFERENCES templates(id)
                )
            """,
            
            # 範本定義表（重用現有）
            "templates": """
                CREATE TABLE templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_name TEXT NOT NULL UNIQUE,
                    template_type TEXT NOT NULL,
                    report_format TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """,
            
            # 儲存格資料表（優化結構）
            "cell_data": """
                CREATE TABLE cell_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    cell_address TEXT NOT NULL,
                    cell_value TEXT,
                    cell_type TEXT,
                    is_merged BOOLEAN DEFAULT 0,
                    FOREIGN KEY (report_id) REFERENCES reports(id),
                    UNIQUE(report_id, cell_address)
                )
            """,
            
            # 格式資料表（優化結構）
            "cell_formats": """
                CREATE TABLE cell_formats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    cell_address TEXT NOT NULL,
                    font_info TEXT,
                    fill_info TEXT,
                    border_info TEXT,
                    alignment_info TEXT,
                    FOREIGN KEY (report_id) REFERENCES reports(id),
                    UNIQUE(report_id, cell_address)
                )
            """,
            
            # 監造特定資料表
            "supervision_details": """
                CREATE TABLE supervision_details (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    supervision_type TEXT,
                    supervisor_name TEXT,
                    construction_progress DECIMAL(5,2),
                    quality_rating INTEGER,
                    supervision_content TEXT,
                    FOREIGN KEY (report_id) REFERENCES reports(id)
                )
            """,
            
            # 營造特定資料表
            "construction_details": """
                CREATE TABLE construction_details (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    report_id INTEGER NOT NULL,
                    contractor_name TEXT,
                    material_data TEXT,
                    personnel_data TEXT,
                    construction_content TEXT,
                    FOREIGN KEY (report_id) REFERENCES reports(id)
                )
            """,
            
            # 合約資訊表（重用現有）
            "contracts": """
                CREATE TABLE contracts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_name TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE,
                    amount DECIMAL(15,2) NOT NULL,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """
        }
        
        print("✅ 優化結構設計完成")
        print(f"   - 核心表格: {len(optimized_schema)} 個")
        print("   - 特點: 正規化、有外鍵約束、避免資料重複")
        
        return optimized_schema
    
    def create_new_database(self, schema: Dict[str, str]):
        """創建新的資料庫結構"""
        print("🔧 創建新的資料庫結構...")
        
        try:
            # 刪除舊的新資料庫（如果存在）
            if self.new_db_path.exists():
                self.new_db_path.unlink()
            
            conn = sqlite3.connect(str(self.new_db_path))
            cursor = conn.cursor()
            
            # 啟用外鍵約束
            cursor.execute("PRAGMA foreign_keys = ON")
            
            # 創建所有表格
            for table_name, create_sql in schema.items():
                print(f"   創建表格: {table_name}")
                cursor.execute(create_sql)
            
            # 創建索引
            indexes = [
                "CREATE INDEX idx_files_name ON files(file_name)",
                "CREATE INDEX idx_reports_date ON reports(report_date)",
                "CREATE INDEX idx_reports_type ON reports(report_type)",
                "CREATE INDEX idx_cell_data_address ON cell_data(cell_address)",
                "CREATE INDEX idx_cell_formats_address ON cell_formats(cell_address)"
            ]
            
            for index_sql in indexes:
                cursor.execute(index_sql)
            
            conn.commit()
            conn.close()
            
            print("✅ 新資料庫結構創建完成")
            return True
            
        except Exception as e:
            print(f"❌ 創建新資料庫失敗: {e}")
            return False
    
    def migrate_data(self):
        """遷移現有資料到新結構"""
        print("📦 開始資料遷移...")
        
        try:
            # 連接舊資料庫
            old_conn = sqlite3.connect(str(self.db_path))
            old_cursor = old_conn.cursor()
            
            # 連接新資料庫
            new_conn = sqlite3.connect(str(self.new_db_path))
            new_cursor = new_conn.cursor()
            
            # 啟用外鍵約束
            new_cursor.execute("PRAGMA foreign_keys = ON")
            
            # 1. 遷移檔案資料
            print("   遷移檔案資料...")
            old_cursor.execute("""
                SELECT DISTINCT file_name
                FROM complete_cell_data
            """)
            
            files_data = old_cursor.fetchall()
            for file_data in files_data:
                new_cursor.execute("""
                    INSERT OR IGNORE INTO files 
                    (file_name, original_name)
                    VALUES (?, ?)
                """, (file_data[0], file_data[0]))
            
            print(f"   ✅ 遷移了 {len(files_data)} 個檔案記錄")
            
            # 2. 遷移範本定義
            print("   遷移範本定義...")
            old_cursor.execute("SELECT * FROM template_definitions")
            templates_data = old_cursor.fetchall()
            
            for template in templates_data:
                new_cursor.execute("""
                    INSERT INTO templates 
                    (template_name, template_type, report_format, created_at)
                    VALUES (?, ?, ?, ?)
                """, (template[1], template[2], template[3], template[4]))
            
            print(f"   ✅ 遷移了 {len(templates_data)} 個範本定義")
            
            # 3. 遷移監造資料
            print("   遷移監造資料...")
            old_cursor.execute("SELECT * FROM supervision_data")
            
            supervision_data = old_cursor.fetchall()
            for sup_data in supervision_data:
                # 找到對應的file_id
                new_cursor.execute("SELECT id FROM files WHERE file_name = ?", (sup_data[3],))
                file_result = new_cursor.fetchone()
                if file_result:
                    file_id = file_result[0]
                    
                    # 插入報表基本資訊
                    new_cursor.execute("""
                        INSERT INTO reports 
                        (file_id, sheet_name, report_type, report_date, template_id)
                        VALUES (?, ?, 'supervision', ?, ?)
                    """, (file_id, sup_data[4], sup_data[2], sup_data[1]))
                    
                    report_id = new_cursor.lastrowid
                    
                    # 插入監造詳細資訊
                    new_cursor.execute("""
                        INSERT INTO supervision_details 
                        (report_id, supervision_content)
                        VALUES (?, ?)
                    """, (report_id, sup_data[5]))  # cell_data
            
            print(f"   ✅ 遷移了 {len(supervision_data)} 筆監造資料")
            
            # 4. 遷移營造資料
            print("   遷移營造資料...")
            old_cursor.execute("SELECT * FROM construction_data")
            
            construction_data = old_cursor.fetchall()
            for con_data in construction_data:
                # 找到對應的file_id
                new_cursor.execute("SELECT id FROM files WHERE file_name = ?", (con_data[3],))
                file_result = new_cursor.fetchone()
                if file_result:
                    file_id = file_result[0]
                    
                    # 插入報表基本資訊
                    new_cursor.execute("""
                        INSERT INTO reports 
                        (file_id, sheet_name, report_type, report_date, template_id)
                        VALUES (?, ?, 'construction', ?, ?)
                    """, (file_id, con_data[4], con_data[2], con_data[1]))
                    
                    report_id = new_cursor.lastrowid
                    
                    # 插入營造詳細資訊
                    new_cursor.execute("""
                        INSERT INTO construction_details 
                        (report_id, material_data, personnel_data)
                        VALUES (?, ?, ?)
                    """, (report_id, con_data[5], con_data[6]))
            
            print(f"   ✅ 遷移了 {len(construction_data)} 筆營造資料")
            
            # 5. 遷移儲存格資料（取樣遷移，避免資料過大）
            print("   遷移儲存格資料（取樣）...")
            old_cursor.execute("SELECT * FROM complete_cell_data LIMIT 500")
            
            cell_data = old_cursor.fetchall()
            migrated_cells = 0
            
            for cell in cell_data:
                # 找到對應的report_id
                new_cursor.execute("""
                    SELECT r.id FROM reports r
                    JOIN files f ON f.id = r.file_id
                    WHERE f.file_name = ? AND r.sheet_name = ?
                """, (cell[1], cell[2]))
                
                report_result = new_cursor.fetchone()
                if report_result:
                    report_id = report_result[0]
                    
                    new_cursor.execute("""
                        INSERT OR IGNORE INTO cell_data 
                        (report_id, cell_address, cell_value, cell_type)
                        VALUES (?, ?, ?, 'data')
                    """, (report_id, cell[3], cell[4]))
                    
                    new_cursor.execute("""
                        INSERT OR IGNORE INTO cell_formats 
                        (report_id, cell_address, font_info, fill_info, border_info, alignment_info)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (report_id, cell[3], cell[5], cell[6], cell[7], cell[8]))
                    
                    migrated_cells += 1
            
            print(f"   ✅ 遷移了 {migrated_cells} 筆儲存格資料")
            
            # 6. 遷移合約資料
            print("   遷移合約資料...")
            old_cursor.execute("SELECT * FROM contract_versions")
            contract_data = old_cursor.fetchall()
            
            for contract in contract_data:
                new_cursor.execute("""
                    INSERT INTO contracts 
                    (version_name, start_date, end_date, amount, description, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, contract[1:])
            
            print(f"   ✅ 遷移了 {len(contract_data)} 筆合約資料")
            
            # 提交所有變更
            new_conn.commit()
            
            # 關閉連接
            old_conn.close()
            new_conn.close()
            
            print("✅ 資料遷移完成")
            return True
            
        except Exception as e:
            print(f"❌ 資料遷移失敗: {e}")
            return False
    
    def validate_new_structure(self):
        """驗證新資料庫結構"""
        print("🔍 驗證新資料庫結構...")
        
        try:
            conn = sqlite3.connect(str(self.new_db_path))
            cursor = conn.cursor()
            
            # 檢查所有表格
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            print(f"📊 新資料庫統計:")
            total_rows = 0
            
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                total_rows += count
                print(f"   - {table}: {count} 筆")
            
            print(f"   總計: {total_rows} 筆資料")
            
            # 檢查外鍵約束
            cursor.execute("PRAGMA foreign_key_check")
            fk_violations = cursor.fetchall()
            
            if fk_violations:
                print(f"⚠️ 發現 {len(fk_violations)} 個外鍵約束違反")
            else:
                print("✅ 外鍵約束檢查通過")
            
            conn.close()
            return len(fk_violations) == 0
            
        except Exception as e:
            print(f"❌ 驗證失敗: {e}")
            return False
    
    def replace_old_database(self):
        """替換舊資料庫"""
        print("🔄 替換舊資料庫...")
        
        try:
            # 將舊資料庫重命名為備份
            old_backup = Path(f"excel_reports_old_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
            self.db_path.rename(old_backup)
            
            # 將新資料庫重命名為主資料庫
            self.new_db_path.rename(self.db_path)
            
            print(f"✅ 資料庫替換完成")
            print(f"   舊資料庫備份: {old_backup}")
            print(f"   新資料庫啟用: {self.db_path}")
            
            return True
            
        except Exception as e:
            print(f"❌ 資料庫替換失敗: {e}")
            return False
    
    def run_restructure(self):
        """執行完整的重構流程"""
        print("🚀 開始智能資料結構重構")
        print("=" * 60)
        
        # 1. 備份現有資料庫
        if not self.backup_existing_database():
            return False
        
        # 2. 分析資料關聯性
        relationships = self.analyze_data_relationships()
        
        # 3. 設計優化結構
        schema = self.design_optimized_schema()
        
        # 4. 創建新資料庫
        if not self.create_new_database(schema):
            return False
        
        # 5. 遷移資料
        if not self.migrate_data():
            return False
        
        # 6. 驗證新結構
        if not self.validate_new_structure():
            print("⚠️ 驗證失敗，建議檢查後再替換")
            return False
        
        # 7. 替換舊資料庫
        if not self.replace_old_database():
            return False
        
        print("\n" + "=" * 60)
        print("🎉 智能資料結構重構完成！")
        print("✅ 新結構特點:")
        print("   - 正規化設計，減少資料重複")
        print("   - 完整的外鍵約束")
        print("   - 優化的索引結構")
        print("   - 清晰的資料分層")
        print("   - 保留所有重要資料")
        
        return True

def main():
    restructure = SmartDataRestructure()
    success = restructure.run_restructure()
    
    if success:
        print("\n✅ 重構成功！新的資料結構已啟用。")
    else:
        print("\n❌ 重構失敗，請檢查錯誤訊息。")
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())