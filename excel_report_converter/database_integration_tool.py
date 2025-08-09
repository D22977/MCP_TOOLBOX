#!/usr/bin/env python3
"""
資料庫整合工具
整合舊資料，建立正確的資料庫結構
"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path

class DatabaseIntegrationTool:
    """資料庫整合工具"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.backup_path = f"excel_reports_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
    def integrate_database(self):
        """整合資料庫"""
        
        print("🔧 資料庫整合工具")
        print("=" * 50)
        
        # 1. 備份現有資料庫
        self._backup_database()
        
        # 2. 分析現有資料結構
        current_structure = self._analyze_current_structure()
        
        # 3. 設計新的資料庫結構
        new_structure = self._design_new_structure()
        
        # 4. 建立新的資料表
        self._create_new_tables()
        
        # 5. 遷移現有資料
        self._migrate_existing_data(current_structure)
        
        # 6. 驗證整合結果
        self._verify_integration()
        
        print("✅ 資料庫整合完成")
    
    def _backup_database(self):
        """備份現有資料庫"""
        
        print("💾 備份現有資料庫...")
        
        if os.path.exists(self.db_path):
            import shutil
            shutil.copy2(self.db_path, self.backup_path)
            print(f"✅ 備份完成: {self.backup_path}")
        else:
            print("⚠️ 原始資料庫不存在")
    
    def _analyze_current_structure(self):
        """分析現有資料結構"""
        
        print("🔍 分析現有資料結構...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        structure = {
            'tables': {},
            'data_summary': {}
        }
        
        # 獲取所有表格
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            # 獲取表格結構
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            
            # 獲取資料量
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            
            structure['tables'][table] = {
                'columns': columns,
                'count': count
            }
            
            print(f"  📋 {table}: {count} 筆記錄")
        
        # 特別分析complete_cell_data
        if 'complete_cell_data' in tables:
            cursor.execute("""
                SELECT file_name, sheet_name, COUNT(*) as cell_count
                FROM complete_cell_data 
                GROUP BY file_name, sheet_name
                ORDER BY cell_count DESC
            """)
            
            cell_distribution = cursor.fetchall()
            structure['data_summary']['cell_distribution'] = cell_distribution
            
            print("  📊 儲存格分布:")
            for file_name, sheet_name, count in cell_distribution:
                print(f"    {file_name} - {sheet_name}: {count} 個儲存格")
        
        conn.close()
        return structure
    
    def _design_new_structure(self):
        """設計新的資料庫結構"""
        
        print("🏗️ 設計新的資料庫結構...")
        
        new_structure = {
            # 範本管理
            'template_definitions': {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'template_name': 'TEXT NOT NULL',
                'template_type': 'TEXT NOT NULL', # supervision, construction
                'report_format': 'TEXT NOT NULL', # daily, weekly, monthly
                'created_at': 'DATETIME DEFAULT CURRENT_TIMESTAMP'
            },
            
            # 儲存格映射
            'cell_mappings': {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'template_id': 'INTEGER',
                'cell_address': 'TEXT NOT NULL',
                'cell_type': 'TEXT NOT NULL', # fixed, variable, calculated
                'content_type': 'TEXT', # text, date, number
                'default_value': 'TEXT',
                'FOREIGN KEY (template_id)': 'REFERENCES template_definitions(id)'
            },
            
            # 監造資料
            'supervision_data': {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'template_id': 'INTEGER',
                'report_date': 'DATE NOT NULL',
                'file_name': 'TEXT NOT NULL',
                'sheet_name': 'TEXT NOT NULL',
                'cell_data': 'TEXT', # JSON格式的儲存格資料
                'format_data': 'TEXT', # JSON格式的格式資料
                'created_at': 'DATETIME DEFAULT CURRENT_TIMESTAMP',
                'FOREIGN KEY (template_id)': 'REFERENCES template_definitions(id)'
            },
            
            # 營造資料
            'construction_data': {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'template_id': 'INTEGER',
                'report_date': 'DATE NOT NULL',
                'file_name': 'TEXT NOT NULL',
                'sheet_name': 'TEXT NOT NULL',
                'material_data': 'TEXT', # 材料資料
                'personnel_data': 'TEXT', # 人員機具資料
                'created_at': 'DATETIME DEFAULT CURRENT_TIMESTAMP',
                'FOREIGN KEY (template_id)': 'REFERENCES template_definitions(id)'
            },
            
            # 格式資料 (保留原有的complete_cell_data但重新組織)
            'format_repository': {
                'id': 'INTEGER PRIMARY KEY AUTOINCREMENT',
                'template_id': 'INTEGER',
                'cell_address': 'TEXT NOT NULL',
                'font_info': 'TEXT',
                'fill_info': 'TEXT',
                'border_info': 'TEXT',
                'alignment_info': 'TEXT',
                'is_merged': 'BOOLEAN',
                'FOREIGN KEY (template_id)': 'REFERENCES template_definitions(id)'
            }
        }
        
        print("✅ 新結構設計完成:")
        for table_name, columns in new_structure.items():
            print(f"  📋 {table_name}: {len(columns)} 個欄位")
        
        return new_structure
    
    def _create_new_tables(self):
        """建立新的資料表"""
        
        print("🔨 建立新的資料表...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 建立範本定義表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS template_definitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_name TEXT NOT NULL,
                template_type TEXT NOT NULL,
                report_format TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 建立儲存格映射表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cell_mappings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id INTEGER,
                cell_address TEXT NOT NULL,
                cell_type TEXT NOT NULL,
                content_type TEXT,
                default_value TEXT,
                FOREIGN KEY (template_id) REFERENCES template_definitions(id)
            )
        ''')
        
        # 建立監造資料表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS supervision_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id INTEGER,
                report_date DATE NOT NULL,
                file_name TEXT NOT NULL,
                sheet_name TEXT NOT NULL,
                cell_data TEXT,
                format_data TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES template_definitions(id)
            )
        ''')
        
        # 建立營造資料表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS construction_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id INTEGER,
                report_date DATE NOT NULL,
                file_name TEXT NOT NULL,
                sheet_name TEXT NOT NULL,
                material_data TEXT,
                personnel_data TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (template_id) REFERENCES template_definitions(id)
            )
        ''')
        
        # 建立格式資料庫
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS format_repository (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_id INTEGER,
                cell_address TEXT NOT NULL,
                font_info TEXT,
                fill_info TEXT,
                border_info TEXT,
                alignment_info TEXT,
                is_merged BOOLEAN,
                FOREIGN KEY (template_id) REFERENCES template_definitions(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        print("✅ 新資料表建立完成")
    
    def _migrate_existing_data(self, current_structure):
        """遷移現有資料"""
        
        print("📦 遷移現有資料...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. 建立範本定義
        templates = [
            ('supervision_weekly', 'supervision', 'weekly'),
            ('supervision_monthly', 'supervision', 'monthly'),
            ('construction_materials', 'construction', 'materials'),
            ('construction_personnel', 'construction', 'personnel')
        ]
        
        for template_name, template_type, report_format in templates:
            cursor.execute('''
                INSERT OR IGNORE INTO template_definitions 
                (template_name, template_type, report_format)
                VALUES (?, ?, ?)
            ''', (template_name, template_type, report_format))
        
        # 2. 遷移complete_cell_data到新結構
        if 'complete_cell_data' in current_structure['tables']:
            cursor.execute('''
                SELECT file_name, sheet_name, cell_address, cell_value,
                       font_info, fill_info, border_info, alignment_info, is_merged
                FROM complete_cell_data
            ''')
            
            old_data = cursor.fetchall()
            migrated_count = 0
            
            for row in old_data:
                file_name, sheet_name, cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged = row
                
                # 根據工作表類型決定範本ID
                template_id = self._determine_template_id(sheet_name)
                
                # 遷移到監造資料或營造資料
                if '報表' in sheet_name:
                    # 監造資料
                    cell_data = json.dumps({
                        cell_address: {
                            'value': cell_value,
                            'font_info': font_info,
                            'fill_info': fill_info,
                            'border_info': border_info,
                            'alignment_info': alignment_info
                        }
                    }, ensure_ascii=False)
                    
                    cursor.execute('''
                        INSERT OR IGNORE INTO supervision_data 
                        (template_id, report_date, file_name, sheet_name, cell_data)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (template_id, '2024-02-26', file_name, sheet_name, cell_data))
                
                else:
                    # 營造資料
                    if '材料' in sheet_name:
                        cursor.execute('''
                            INSERT OR IGNORE INTO construction_data 
                            (template_id, report_date, file_name, sheet_name, material_data)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (template_id, '2024-02-26', file_name, sheet_name, cell_value))
                    
                    elif '人員' in sheet_name:
                        cursor.execute('''
                            INSERT OR IGNORE INTO construction_data 
                            (template_id, report_date, file_name, sheet_name, personnel_data)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (template_id, '2024-02-26', file_name, sheet_name, cell_value))
                
                # 遷移格式資料
                cursor.execute('''
                    INSERT OR IGNORE INTO format_repository 
                    (template_id, cell_address, font_info, fill_info, border_info, alignment_info, is_merged)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (template_id, cell_address, font_info, fill_info, border_info, alignment_info, is_merged))
                
                migrated_count += 1
            
            print(f"✅ 遷移了 {migrated_count} 筆資料")
        
        conn.commit()
        conn.close()
    
    def _determine_template_id(self, sheet_name):
        """根據工作表名稱決定範本ID"""
        
        if '週報表' in sheet_name:
            return 1  # supervision_weekly
        elif '月報表' in sheet_name:
            return 2  # supervision_monthly
        elif '材料' in sheet_name:
            return 3  # construction_materials
        elif '人員' in sheet_name:
            return 4  # construction_personnel
        else:
            return 1  # 預設為監造週報
    
    def _verify_integration(self):
        """驗證整合結果"""
        
        print("🔍 驗證整合結果...")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 檢查新表格的資料量
        new_tables = ['template_definitions', 'supervision_data', 'construction_data', 'format_repository']
        
        for table in new_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  📊 {table}: {count} 筆記錄")
        
        # 檢查範本定義
        cursor.execute("SELECT template_name, template_type, report_format FROM template_definitions")
        templates = cursor.fetchall()
        
        print("  📋 範本定義:")
        for template_name, template_type, report_format in templates:
            print(f"    {template_name} ({template_type} - {report_format})")
        
        conn.close()
        
        print("✅ 整合驗證完成")

def main():
    """主程式"""
    
    integrator = DatabaseIntegrationTool()
    integrator.integrate_database()
    
    print("\n🎯 下一步:")
    print("1. 重啟Kiro載入MCP資料庫工具")
    print("2. 使用sql-analyzer分析新的資料庫結構")
    print("3. 基於新結構重新生成範本")
    print("4. 測試準確率是否達到95%+")

if __name__ == '__main__':
    main()