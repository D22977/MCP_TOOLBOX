#!/usr/bin/env python3
"""
整合動態內容重組系統
基於現有工具：DatabaseManager, SnapshotComparisonValidator, DynamicContentReorganizer
"""

import sys
import os
import sqlite3
import json
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# 添加路徑
sys.path.append('.')
sys.path.append('excel_report_converter/src')

# 導入現有工具
from database.database_manager import DatabaseManager
from validation.snapshot_comparison_validator import SnapshotComparisonValidator
from dynamic_content_reorganizer import DynamicContentReorganizer

class DynamicContentSystemIntegrator:
    """動態內容系統整合器 - 整合現有工具"""
    
    def __init__(self):
        print("🔧 初始化動態內容系統整合器...")
        
        # 初始化現有工具
        self.db_manager = DatabaseManager("excel_report_converter/excel_reports.db")
        self.snapshot_validator = SnapshotComparisonValidator(self.db_manager)
        self.content_reorganizer = DynamicContentReorganizer("excel_report_converter/excel_reports.db")
        
        # 輸出目錄
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        print("  ✅ 資料庫管理器已連接")
        print("  ✅ 快照比對驗證器已連接")
        print("  ✅ 動態內容重組器已連接")
    
    def create_snapshot_database_collection(self) -> str:
        """創建快照資料庫集合唯一檔案"""
        
        print("📊 創建快照資料庫集合...")
        
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 1. 獲取所有快照相關的表格
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            all_tables = [table[0] for table in cursor.fetchall()]
            
            snapshot_collection = {
                'created': datetime.now().isoformat(),
                'database_path': self.db_manager.db_path,
                'tables': {},
                'snapshot_data': {},
                'validation_info': {}
            }
            
            print(f"  📋 發現 {len(all_tables)} 個資料表")
            
            # 2. 分析每個表格
            for table_name in all_tables:
                print(f"    🔍 分析表格: {table_name}")
                
                # 獲取表格結構
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                
                # 獲取資料筆數
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]
                
                snapshot_collection['tables'][table_name] = {
                    'columns': [{'name': col[1], 'type': col[2]} for col in columns],
                    'row_count': row_count,
                    'has_snapshot_data': self._check_snapshot_data(cursor, table_name)
                }
            
            # 3. 特別處理complete_cell_data表格（主要快照資料）
            if 'complete_cell_data' in all_tables:
                print("  📸 處理快照資料...")
                snapshot_collection['snapshot_data'] = self._extract_snapshot_data(cursor)
            
            # 4. 驗證資料完整性
            print("  🔍 驗證資料完整性...")
            snapshot_collection['validation_info'] = self._validate_snapshot_integrity(cursor)
            
            conn.close()
            
            # 5. 儲存集合檔案
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            collection_file = self.output_dir / f"snapshot_database_collection_{timestamp}.json"
            
            with open(collection_file, 'w', encoding='utf-8') as f:
                json.dump(snapshot_collection, f, ensure_ascii=False, indent=2, default=str)
            
            print(f"  💾 快照資料庫集合已儲存: {collection_file.name}")
            return str(collection_file)
            
        except Exception as e:
            print(f"  ❌ 創建快照資料庫集合失敗: {e}")
            return None
    
    def _check_snapshot_data(self, cursor, table_name: str) -> bool:
        """檢查表格是否包含快照資料"""
        
        try:
            # 檢查是否有日期相關欄位
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            
            date_columns = [col for col in columns if 'date' in col.lower() or 'time' in col.lower()]
            
            if date_columns:
                # 檢查是否有2024年2月的資料（已知快照期間）
                for date_col in date_columns:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name} WHERE {date_col} LIKE '%2024-02%'")
                        count = cursor.fetchone()[0]
                        if count > 0:
                            return True
                    except:
                        continue
            
            return False
            
        except Exception:
            return False
    
    def _extract_snapshot_data(self, cursor) -> Dict[str, Any]:
        """提取快照資料"""
        
        snapshot_data = {
            'construction_files': [],
            'supervision_files': [],
            'date_range': {},
            'cell_statistics': {}
        }
        
        try:
            # 獲取營造檔案
            cursor.execute("""
                SELECT DISTINCT file_name, COUNT(DISTINCT sheet_name) as sheet_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%'
                GROUP BY file_name
            """)
            
            construction_files = cursor.fetchall()
            snapshot_data['construction_files'] = [
                {'file': file, 'sheets': count} for file, count in construction_files
            ]
            
            # 獲取監造檔案
            cursor.execute("""
                SELECT DISTINCT file_name, COUNT(DISTINCT sheet_name) as sheet_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%'
                GROUP BY file_name
            """)
            
            supervision_files = cursor.fetchall()
            snapshot_data['supervision_files'] = [
                {'file': file, 'sheets': count} for file, count in supervision_files
            ]
            
            # 獲取日期範圍
            cursor.execute("""
                SELECT MIN(sheet_name) as min_date, MAX(sheet_name) as max_date,
                       COUNT(DISTINCT sheet_name) as total_dates
                FROM complete_cell_data 
                WHERE sheet_name LIKE '____-__-__(%'
            """)
            
            date_info = cursor.fetchone()
            if date_info:
                snapshot_data['date_range'] = {
                    'min_date': date_info[0],
                    'max_date': date_info[1],
                    'total_dates': date_info[2]
                }
            
            # 獲取儲存格統計
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_cells,
                    COUNT(DISTINCT cell_address) as unique_addresses,
                    COUNT(DISTINCT sheet_name) as unique_sheets
                FROM complete_cell_data
            """)
            
            cell_stats = cursor.fetchone()
            if cell_stats:
                snapshot_data['cell_statistics'] = {
                    'total_cells': cell_stats[0],
                    'unique_addresses': cell_stats[1],
                    'unique_sheets': cell_stats[2]
                }
            
            print(f"    📊 營造檔案: {len(snapshot_data['construction_files'])} 個")
            print(f"    📊 監造檔案: {len(snapshot_data['supervision_files'])} 個")
            print(f"    📊 日期範圍: {snapshot_data['date_range'].get('total_dates', 0)} 個日期")
            
        except Exception as e:
            print(f"    ❌ 提取快照資料失敗: {e}")
        
        return snapshot_data
    
    def _validate_snapshot_integrity(self, cursor) -> Dict[str, Any]:
        """驗證快照資料完整性"""
        
        validation_info = {
            'data_consistency': {},
            'missing_data': [],
            'format_issues': [],
            'recommendations': []
        }
        
        try:
            # 檢查資料一致性
            cursor.execute("""
                SELECT file_name, COUNT(*) as cell_count
                FROM complete_cell_data
                GROUP BY file_name
                HAVING cell_count < 100
            """)
            
            low_data_files = cursor.fetchall()
            if low_data_files:
                validation_info['missing_data'] = [
                    {'file': file, 'cell_count': count} for file, count in low_data_files
                ]
            
            # 檢查格式問題
            cursor.execute("""
                SELECT COUNT(*) as null_values
                FROM complete_cell_data
                WHERE cell_value IS NULL OR cell_value = ''
            """)
            
            null_count = cursor.fetchone()[0]
            validation_info['format_issues'] = [
                {'issue': 'null_values', 'count': null_count}
            ]
            
            # 生成建議
            if low_data_files:
                validation_info['recommendations'].append("部分檔案資料不完整，建議重新載入")
            
            if null_count > 1000:
                validation_info['recommendations'].append("大量空值，建議檢查資料載入邏輯")
            
            print(f"    ✅ 資料完整性驗證完成")
            
        except Exception as e:
            print(f"    ❌ 驗證快照完整性失敗: {e}")
        
        return validation_info
    
    def validate_dynamic_filling(self, test_dates: List[str]) -> Dict[str, Any]:
        """驗證動態填入功能"""
        
        print("🧪 開始驗證動態填入功能...")
        
        validation_results = {
            'test_dates': test_dates,
            'validation_time': datetime.now().isoformat(),
            'results': {},
            'overall_score': 0.0,
            'recommendations': []
        }
        
        total_score = 0.0
        
        for test_date in test_dates:
            print(f"  📅 測試日期: {test_date}")
            
            try:
                # 1. 從資料庫獲取營造資料
                construction_data = self._get_construction_data(test_date)
                
                if not construction_data:
                    print(f"    ❌ 無營造資料")
                    validation_results['results'][test_date] = {
                        'status': 'no_data',
                        'score': 0.0,
                        'error': '無營造資料'
                    }
                    continue
                
                # 2. 使用動態內容重組器處理
                reorganized_content = self.content_reorganizer.reorganize_construction_content(construction_data)
                
                # 3. 創建測試範本
                test_template = self.content_reorganizer.create_reorganized_template(test_date, construction_data)
                
                if test_template:
                    # 4. 驗證結果
                    score = self._validate_template_result(test_template, construction_data, test_date)
                    total_score += score
                    
                    # 5. 儲存測試結果
                    test_file = self.output_dir / f"dynamic_fill_test_{test_date.replace('-', '')}.xlsx"
                    test_template.save(test_file)
                    
                    validation_results['results'][test_date] = {
                        'status': 'success',
                        'score': score,
                        'pattern': reorganized_content.get('pattern', 'unknown'),
                        'test_file': str(test_file)
                    }
                    
                    print(f"    ✅ 測試成功，得分: {score:.1f}%")
                else:
                    validation_results['results'][test_date] = {
                        'status': 'failed',
                        'score': 0.0,
                        'error': '範本創建失敗'
                    }
                    print(f"    ❌ 範本創建失敗")
                
            except Exception as e:
                validation_results['results'][test_date] = {
                    'status': 'error',
                    'score': 0.0,
                    'error': str(e)
                }
                print(f"    ❌ 測試錯誤: {e}")
        
        # 計算總體得分
        successful_tests = [r for r in validation_results['results'].values() if r['status'] == 'success']
        if successful_tests:
            validation_results['overall_score'] = total_score / len(successful_tests)
        
        # 生成建議
        if validation_results['overall_score'] >= 80:
            validation_results['recommendations'].append("動態填入功能運作良好")
        elif validation_results['overall_score'] >= 60:
            validation_results['recommendations'].append("動態填入功能基本正常，建議優化")
        else:
            validation_results['recommendations'].append("動態填入功能需要重大改進")
        
        print(f"  📊 總體得分: {validation_results['overall_score']:.1f}%")
        
        return validation_results
    
    def _get_construction_data(self, test_date: str) -> Dict[str, Any]:
        """從資料庫獲取營造資料"""
        
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            date_obj = date.fromisoformat(test_date)
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[date_obj.weekday()]
            sheet_name = f"{test_date}({weekday})"
            
            # 查詢營造資料
            cursor.execute("""
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%' 
                AND sheet_name = ?
                AND cell_value IS NOT NULL
                AND cell_value != ''
            """, (sheet_name,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # 轉換為字典
            construction_data = {cell: value for cell, value in rows}
            
            print(f"    📊 載入營造資料: {len(construction_data)} 個儲存格")
            return construction_data
            
        except Exception as e:
            print(f"    ❌ 載入營造資料失敗: {e}")
            return {}
    
    def _validate_template_result(self, template, construction_data: Dict[str, Any], test_date: str) -> float:
        """驗證範本結果"""
        
        try:
            ws = template.active
            score = 0.0
            total_checks = 0
            
            # 檢查關鍵儲存格
            key_cells = ['A10', 'A11', 'A13', 'A14', 'A15', 'A17', 'A25']
            
            for cell_ref in key_cells:
                total_checks += 1
                cell_value = ws[cell_ref].value
                
                if cell_ref in ['A17', 'A25']:
                    # 固定標題儲存格
                    if cell_value and '監督' in str(cell_value):
                        score += 1
                elif cell_ref in construction_data:
                    # 營造資料儲存格
                    if cell_value == construction_data[cell_ref]:
                        score += 1
                elif cell_value is None:
                    # 快照影響儲存格
                    score += 0.5  # 部分分數
            
            return (score / total_checks) * 100 if total_checks > 0 else 0.0
            
        except Exception as e:
            print(f"    ❌ 驗證範本結果失敗: {e}")
            return 0.0
    
    def generate_integration_report(self, collection_file: str, validation_results: Dict[str, Any]) -> str:
        """生成整合報告"""
        
        print("📄 生成整合報告...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"dynamic_content_integration_report_{timestamp}.json"
        
        integration_report = {
            'report_time': datetime.now().isoformat(),
            'system_components': {
                'database_manager': 'active',
                'snapshot_validator': 'active',
                'content_reorganizer': 'active'
            },
            'snapshot_collection_file': collection_file,
            'validation_results': validation_results,
            'system_status': 'integrated',
            'next_steps': [
                '1. 載入111年12月營造資料到資料庫',
                '2. 執行完整的動態填入測試',
                '3. 與現有監造資料比對驗證',
                '4. 優化動態內容重組邏輯',
                '5. 部署到生產環境'
            ]
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(integration_report, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"  💾 整合報告已儲存: {report_file.name}")
        return str(report_file)

def main():
    """主函數 - 執行系統整合和驗證"""
    
    print("🚀 啟動動態內容系統整合")
    print("=" * 60)
    
    integrator = DynamicContentSystemIntegrator()
    
    try:
        # 1. 創建快照資料庫集合
        print("\n📊 步驟1: 創建快照資料庫集合")
        collection_file = integrator.create_snapshot_database_collection()
        
        if not collection_file:
            print("❌ 快照資料庫集合創建失敗，終止整合")
            return
        
        # 2. 驗證動態填入功能
        print("\n🧪 步驟2: 驗證動態填入功能")
        test_dates = ['2024-02-01', '2024-02-02', '2024-02-03']  # 使用已知有資料的日期
        validation_results = integrator.validate_dynamic_filling(test_dates)
        
        # 3. 生成整合報告
        print("\n📄 步驟3: 生成整合報告")
        report_file = integrator.generate_integration_report(collection_file, validation_results)
        
        print(f"\n✅ 系統整合完成！")
        print(f"📁 快照集合檔案: {Path(collection_file).name}")
        print(f"📁 整合報告: {Path(report_file).name}")
        print(f"📊 動態填入得分: {validation_results['overall_score']:.1f}%")
        
    except Exception as e:
        print(f"❌ 系統整合失敗: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()