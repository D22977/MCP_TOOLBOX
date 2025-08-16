#!/usr/bin/env python3
"""
簡化版動態填入驗證器
直接使用現有資料庫結構，不依賴複雜的DatabaseManager
"""

import sqlite3
import json
import openpyxl
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# 直接導入動態內容重組器
from dynamic_content_reorganizer import DynamicContentReorganizer

class SimpleDynamicFillingValidator:
    """簡化版動態填入驗證器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.content_reorganizer = DynamicContentReorganizer(self.db_path)
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        print("🔧 簡化版動態填入驗證器初始化完成")
    
    def create_snapshot_database_collection(self) -> str:
        """創建快照資料庫集合檔案"""
        
        print("📊 創建快照資料庫集合...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 獲取基本資訊
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [table[0] for table in cursor.fetchall()]
            
            # 創建集合資料
            collection = {
                'created': datetime.now().isoformat(),
                'database_path': self.db_path,
                'tables': {},
                'snapshot_summary': {}
            }
            
            # 分析每個表格
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                collection['tables'][table] = {'row_count': count}
                print(f"  📋 {table}: {count} 筆資料")
            
            # 分析complete_cell_data（主要快照資料）
            if 'complete_cell_data' in tables:
                print("  📸 分析快照資料...")
                
                # 營造檔案
                cursor.execute("""
                    SELECT DISTINCT file_name, COUNT(DISTINCT sheet_name) as sheets
                    FROM complete_cell_data 
                    WHERE file_name LIKE '%(c)%'
                    GROUP BY file_name
                """)
                construction_files = cursor.fetchall()
                
                # 監造檔案
                cursor.execute("""
                    SELECT DISTINCT file_name, COUNT(DISTINCT sheet_name) as sheets
                    FROM complete_cell_data 
                    WHERE file_name LIKE '%(i)%'
                    GROUP BY file_name
                """)
                supervision_files = cursor.fetchall()
                
                # 日期範圍
                cursor.execute("""
                    SELECT COUNT(DISTINCT sheet_name) as total_dates
                    FROM complete_cell_data 
                    WHERE sheet_name LIKE '____-__-__(%'
                """)
                date_count = cursor.fetchone()[0]
                
                collection['snapshot_summary'] = {
                    'construction_files': [{'file': f, 'sheets': s} for f, s in construction_files],
                    'supervision_files': [{'file': f, 'sheets': s} for f, s in supervision_files],
                    'total_dates': date_count
                }
                
                print(f"    📊 營造檔案: {len(construction_files)} 個")
                print(f"    📊 監造檔案: {len(supervision_files)} 個")
                print(f"    📊 總日期數: {date_count} 個")
            
            conn.close()
            
            # 儲存集合檔案
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            collection_file = self.output_dir / f"snapshot_collection_{timestamp}.json"
            
            with open(collection_file, 'w', encoding='utf-8') as f:
                json.dump(collection, f, ensure_ascii=False, indent=2, default=str)
            
            print(f"  💾 快照集合已儲存: {collection_file.name}")
            return str(collection_file)
            
        except Exception as e:
            print(f"  ❌ 創建快照集合失敗: {e}")
            return None
    
    def validate_dynamic_filling_with_real_data(self) -> Dict[str, Any]:
        """使用真實資料驗證動態填入"""
        
        print("🧪 使用真實資料驗證動態填入...")
        
        # 測試111年12月17日和25日（我們分析過的真實資料）
        test_cases = [
            {
                'date': '2022-12-17',
                'expected_pattern': 'basic_pattern',
                'description': '基礎模式 - A12、A13空白'
            },
            {
                'date': '2022-12-25', 
                'expected_pattern': 'expanded_pattern',
                'description': '擴展模式 - A12、A13有內容'
            }
        ]
        
        validation_results = {
            'test_time': datetime.now().isoformat(),
            'test_cases': [],
            'overall_score': 0.0,
            'recommendations': []
        }
        
        total_score = 0.0
        
        for test_case in test_cases:
            test_date = test_case['date']
            print(f"  📅 測試 {test_date} ({test_case['description']})")
            
            try:
                # 1. 從資料庫獲取真實營造資料
                construction_data = self._get_real_construction_data(test_date)
                
                if not construction_data:
                    print(f"    ❌ 無法獲取 {test_date} 的營造資料")
                    validation_results['test_cases'].append({
                        'date': test_date,
                        'status': 'no_data',
                        'score': 0.0
                    })
                    continue
                
                print(f"    📊 載入 {len(construction_data)} 個儲存格資料")
                
                # 2. 使用動態內容重組器分析
                reorganized = self.content_reorganizer.reorganize_construction_content(construction_data)
                detected_pattern = reorganized.get('pattern', 'unknown')
                
                print(f"    🔍 檢測模式: {detected_pattern}")
                print(f"    🎯 預期模式: {test_case['expected_pattern']}")
                
                # 3. 創建測試範本
                test_template = self.content_reorganizer.create_reorganized_template(test_date, construction_data)
                
                if test_template:
                    # 4. 驗證結果
                    score = self._validate_reorganized_template(test_template, construction_data, detected_pattern)
                    total_score += score
                    
                    # 5. 儲存測試檔案
                    test_file = self.output_dir / f"dynamic_test_{test_date.replace('-', '')}.xlsx"
                    test_template.save(test_file)
                    
                    # 6. 記錄結果
                    validation_results['test_cases'].append({
                        'date': test_date,
                        'status': 'success',
                        'score': score,
                        'detected_pattern': detected_pattern,
                        'expected_pattern': test_case['expected_pattern'],
                        'pattern_match': detected_pattern == test_case['expected_pattern'],
                        'test_file': str(test_file),
                        'construction_data_count': len(construction_data)
                    })
                    
                    print(f"    ✅ 測試成功，得分: {score:.1f}%")
                    print(f"    📁 測試檔案: {test_file.name}")
                else:
                    validation_results['test_cases'].append({
                        'date': test_date,
                        'status': 'template_failed',
                        'score': 0.0
                    })
                    print(f"    ❌ 範本創建失敗")
                
            except Exception as e:
                validation_results['test_cases'].append({
                    'date': test_date,
                    'status': 'error',
                    'score': 0.0,
                    'error': str(e)
                })
                print(f"    ❌ 測試錯誤: {e}")
        
        # 計算總體得分
        successful_tests = [t for t in validation_results['test_cases'] if t['status'] == 'success']
        if successful_tests:
            validation_results['overall_score'] = total_score / len(successful_tests)
        
        # 生成建議
        pattern_matches = sum(1 for t in successful_tests if t.get('pattern_match', False))
        
        validation_results['recommendations'] = [
            f"成功測試: {len(successful_tests)}/{len(test_cases)} 個案例",
            f"模式識別準確率: {pattern_matches}/{len(successful_tests)} ({pattern_matches/len(successful_tests)*100:.1f}%)" if successful_tests else "無成功案例",
            f"動態填入得分: {validation_results['overall_score']:.1f}%"
        ]
        
        if validation_results['overall_score'] >= 80:
            validation_results['recommendations'].append("✅ 動態填入功能運作優良")
        elif validation_results['overall_score'] >= 60:
            validation_results['recommendations'].append("⚠️ 動態填入功能基本正常，建議優化")
        else:
            validation_results['recommendations'].append("❌ 動態填入功能需要改進")
        
        print(f"  📊 總體得分: {validation_results['overall_score']:.1f}%")
        
        return validation_results
    
    def _get_real_construction_data(self, test_date: str) -> Dict[str, Any]:
        """獲取真實的營造資料"""
        
        try:
            conn = sqlite3.connect(self.db_path)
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
                ORDER BY cell_address
            """, (sheet_name,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # 轉換為字典，重點關注A10~A15區域
            construction_data = {}
            for cell, value in rows:
                construction_data[cell] = value
            
            # 顯示關鍵儲存格
            key_cells = ['A10', 'A11', 'A12', 'A13', 'A14', 'A15', 'A25']
            print(f"    🔍 關鍵儲存格內容:")
            for cell in key_cells:
                if cell in construction_data:
                    value_preview = str(construction_data[cell])[:30] + "..." if len(str(construction_data[cell])) > 30 else str(construction_data[cell])
                    print(f"      {cell}: {value_preview}")
                else:
                    print(f"      {cell}: (空白)")
            
            return construction_data
            
        except Exception as e:
            print(f"    ❌ 獲取營造資料失敗: {e}")
            return {}
    
    def _validate_reorganized_template(self, template, construction_data: Dict[str, Any], pattern: str) -> float:
        """驗證重組後的範本"""
        
        try:
            ws = template.active
            score = 0.0
            total_checks = 0
            
            print(f"    🔍 驗證重組範本 ({pattern})...")
            
            # 檢查施工內容區域 (A10:A13)
            construction_zone_score = 0
            construction_zone_checks = 0
            
            for row in range(10, 14):  # A10~A13
                cell_ref = f'A{row}'
                template_value = ws[cell_ref].value
                original_value = construction_data.get(cell_ref)
                
                construction_zone_checks += 1
                
                if cell_ref == 'A13':
                    # A13的特殊處理邏輯
                    if pattern == 'basic_pattern':
                        # 基礎模式：A13應該是None或固定標題
                        if template_value is None or '監督' in str(template_value):
                            construction_zone_score += 1
                            print(f"      ✅ {cell_ref}: 正確處理快照影響")
                    elif pattern == 'expanded_pattern':
                        # 擴展模式：A13應該保留營造內容
                        if template_value == original_value:
                            construction_zone_score += 1
                            print(f"      ✅ {cell_ref}: 正確保留營造內容")
                else:
                    # 其他儲存格：檢查是否正確填入
                    if template_value == original_value:
                        construction_zone_score += 1
                        print(f"      ✅ {cell_ref}: 內容正確")
                    elif template_value is None and (original_value is None or original_value == ''):
                        construction_zone_score += 1
                        print(f"      ✅ {cell_ref}: 空白處理正確")
            
            # 檢查固定位置 (A17, A25)
            fixed_position_score = 0
            fixed_position_checks = 2
            
            for cell_ref in ['A17', 'A25']:
                template_value = ws[cell_ref].value
                if template_value and ('監督' in str(template_value) or '查核' in str(template_value) or '其他' in str(template_value)):
                    fixed_position_score += 1
                    print(f"      ✅ {cell_ref}: 固定標題正確")
            
            # 計算總分
            total_checks = construction_zone_checks + fixed_position_checks
            total_score = construction_zone_score + fixed_position_score
            
            score = (total_score / total_checks) * 100 if total_checks > 0 else 0.0
            
            print(f"    📊 施工區域得分: {construction_zone_score}/{construction_zone_checks}")
            print(f"    📊 固定位置得分: {fixed_position_score}/{fixed_position_checks}")
            
            return score
            
        except Exception as e:
            print(f"    ❌ 驗證範本失敗: {e}")
            return 0.0
    
    def generate_validation_report(self, collection_file: str, validation_results: Dict[str, Any]) -> str:
        """生成驗證報告"""
        
        print("📄 生成驗證報告...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"dynamic_filling_validation_report_{timestamp}.json"
        
        report = {
            'report_time': datetime.now().isoformat(),
            'snapshot_collection_file': collection_file,
            'validation_results': validation_results,
            'system_status': {
                'dynamic_content_reorganizer': 'active',
                'database_connection': 'active',
                'test_environment': 'ready'
            },
            'conclusions': [],
            'next_actions': []
        }
        
        # 生成結論
        overall_score = validation_results['overall_score']
        if overall_score >= 80:
            report['conclusions'].append("動態填入系統運作優良，可以進入生產環境")
        elif overall_score >= 60:
            report['conclusions'].append("動態填入系統基本功能正常，建議進一步優化")
        else:
            report['conclusions'].append("動態填入系統需要重大改進才能投入使用")
        
        # 生成後續行動
        successful_tests = [t for t in validation_results['test_cases'] if t['status'] == 'success']
        if successful_tests:
            report['next_actions'].extend([
                "1. 載入更多111年12月營造資料進行測試",
                "2. 與現有監造資料進行比對驗證",
                "3. 優化模式識別邏輯",
                "4. 建立自動化測試流程"
            ])
        else:
            report['next_actions'].extend([
                "1. 檢查資料庫資料完整性",
                "2. 修正動態內容重組邏輯",
                "3. 重新測試基本功能"
            ])
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"  💾 驗證報告已儲存: {report_file.name}")
        return str(report_file)

def main():
    """主函數"""
    
    print("🚀 啟動簡化版動態填入驗證")
    print("=" * 50)
    
    validator = SimpleDynamicFillingValidator()
    
    try:
        # 1. 創建快照資料庫集合
        print("\n📊 步驟1: 創建快照資料庫集合")
        collection_file = validator.create_snapshot_database_collection()
        
        if not collection_file:
            print("❌ 快照集合創建失敗")
            return
        
        # 2. 驗證動態填入功能
        print("\n🧪 步驟2: 驗證動態填入功能")
        validation_results = validator.validate_dynamic_filling_with_real_data()
        
        # 3. 生成驗證報告
        print("\n📄 步驟3: 生成驗證報告")
        report_file = validator.generate_validation_report(collection_file, validation_results)
        
        print(f"\n✅ 驗證完成！")
        print(f"📁 快照集合: {Path(collection_file).name}")
        print(f"📁 驗證報告: {Path(report_file).name}")
        print(f"📊 總體得分: {validation_results['overall_score']:.1f}%")
        
        # 顯示建議
        print(f"\n💡 建議:")
        for rec in validation_results['recommendations']:
            print(f"  - {rec}")
        
    except Exception as e:
        print(f"❌ 驗證失敗: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()