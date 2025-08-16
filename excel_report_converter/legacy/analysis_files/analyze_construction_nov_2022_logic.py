#!/usr/bin/env python3
"""
營造日報表2022年11月7、8、9日處置轉換邏輯分析器
使用MCP工具進行深度分析
"""

import sqlite3
import json
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import openpyxl

class ConstructionNov2022LogicAnalyzer:
    """營造日報表2022年11月特定日期處置轉換邏輯分析器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.target_dates = ['2022-12-17', '2022-12-18', '2022-12-19']
        self.construction_files_path = "excel_report_converter/file_convert/營造日周月報表"
        
        # 快照處理邏輯
        self.snapshot_logic = {
            'affected_cells': ['A13', 'A17', 'A25'],
            'construction_mapping': {
                'A10': 'construction_item',      # 施工項目
                'A14': 'material_management',    # 材料管理
                'A16': 'personnel_equipment_1',  # 人員機具1
                'A17': 'personnel_equipment_2'   # 人員機具2
            },
            'supervision_target': {
                'A11:J13': 'construction_content',  # 施工內容區域
                'A15:J17': 'material_content',      # 材料內容區域
                'A19:J21': 'personnel_content'      # 人員機具區域
            }
        }
    
    def analyze_construction_dates_logic(self) -> Dict[str, Any]:
        """分析營造日報表特定日期的處置轉換邏輯"""
        
        print("🔍 營造日報表111年12月17、18、19日處置轉換邏輯分析")
        print("=" * 60)
        
        analysis_results = {
            'dates_analysis': {},
            'conversion_logic': {},
            'snapshot_handling': {},
            'recommendations': []
        }
        
        # 1. 檢查資料庫中的資料
        db_analysis = self._analyze_database_data()
        analysis_results['database_status'] = db_analysis
        
        # 2. 檢查檔案系統中的資料
        file_analysis = self._analyze_file_system_data()
        analysis_results['file_system_status'] = file_analysis
        
        # 3. 分析轉換邏輯
        conversion_analysis = self._analyze_conversion_logic()
        analysis_results['conversion_logic'] = conversion_analysis
        
        # 4. 快照處理邏輯分析
        snapshot_analysis = self._analyze_snapshot_logic()
        analysis_results['snapshot_handling'] = snapshot_analysis
        
        # 5. 生成建議
        recommendations = self._generate_recommendations(analysis_results)
        analysis_results['recommendations'] = recommendations
        
        return analysis_results
    
    def _analyze_database_data(self) -> Dict[str, Any]:
        """分析資料庫中的營造資料"""
        
        print("📊 分析資料庫資料...")
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 檢查complete_cell_data表格
            cursor.execute("""
                SELECT DISTINCT sheet_name, file_name
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%'
                AND (sheet_name LIKE '%2022-11-07%' 
                     OR sheet_name LIKE '%2022-11-08%' 
                     OR sheet_name LIKE '%2022-11-09%')
                ORDER BY sheet_name
            """)
            
            target_data = cursor.fetchall()
            
            db_status = {
                'has_target_dates': len(target_data) > 0,
                'found_sheets': [{'sheet': sheet, 'file': file} for sheet, file in target_data],
                'total_construction_files': 0,
                'available_date_range': []
            }
            
            # 檢查所有營造檔案
            cursor.execute("""
                SELECT DISTINCT file_name, COUNT(DISTINCT sheet_name) as sheet_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%'
                GROUP BY file_name
            """)
            
            construction_files = cursor.fetchall()
            db_status['total_construction_files'] = len(construction_files)
            db_status['construction_files'] = [
                {'file': file, 'sheets': count} for file, count in construction_files
            ]
            
            # 檢查可用日期範圍
            cursor.execute("""
                SELECT DISTINCT substr(sheet_name, 1, 10) as date_part
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%'
                AND sheet_name LIKE '____-__-__(%'
                ORDER BY date_part
            """)
            
            available_dates = cursor.fetchall()
            db_status['available_date_range'] = [date[0] for date in available_dates]
            
            conn.close()
            
            print(f"  📋 目標日期資料: {len(target_data)} 筆")
            print(f"  📁 營造檔案總數: {len(construction_files)} 個")
            print(f"  📅 可用日期範圍: {len(available_dates)} 個")
            
            return db_status
            
        except Exception as e:
            print(f"  ❌ 資料庫分析失敗: {e}")
            return {'error': str(e)}
    
    def _analyze_file_system_data(self) -> Dict[str, Any]:
        """分析檔案系統中的營造資料"""
        
        print("📁 分析檔案系統資料...")
        
        file_status = {
            'nov_2022_files': [],
            'related_files': [],
            'directory_structure': {}
        }
        
        try:
            # 檢查111.11目錄（民國111年11月 = 2022年11月）
            nov_path = Path(self.construction_files_path) / "日報表" / "111.11"
            
            if nov_path.exists():
                nov_files = list(nov_path.glob("*.xlsx"))
                file_status['nov_2022_files'] = [str(f.name) for f in nov_files]
                print(f"  📄 找到111.11目錄，檔案數: {len(nov_files)}")
            else:
                print("  ❌ 111.11目錄不存在")
            
            # 檢查相鄰月份
            for month in ['111.10', '111.12']:
                month_path = Path(self.construction_files_path) / "日報表" / month
                if month_path.exists():
                    month_files = list(month_path.glob("*.xlsx"))
                    file_status['related_files'].append({
                        'month': month,
                        'files': [str(f.name) for f in month_files]
                    })
                    print(f"  📄 {month}目錄: {len(month_files)} 個檔案")
            
            # 檢查目錄結構
            base_path = Path(self.construction_files_path) / "日報表"
            if base_path.exists():
                directories = [d.name for d in base_path.iterdir() if d.is_dir()]
                file_status['directory_structure'] = {
                    'available_months': sorted(directories),
                    'total_months': len(directories)
                }
                print(f"  📂 可用月份: {len(directories)} 個")
            
            return file_status
            
        except Exception as e:
            print(f"  ❌ 檔案系統分析失敗: {e}")
            return {'error': str(e)}
    
    def _analyze_conversion_logic(self) -> Dict[str, Any]:
        """分析轉換邏輯"""
        
        print("🔄 分析轉換邏輯...")
        
        conversion_logic = {
            'standard_mapping': {
                'direct_copy': ['A2', 'A3', 'A4', 'B3', 'B4', 'G4', 'F5'],
                'calculated_fields': ['B5', 'B6', 'D6', 'H5', 'G3'],
                'dynamic_content': ['A10', 'A11', 'A22']
            },
            'snapshot_special_handling': {
                'affected_cells': self.snapshot_logic['affected_cells'],
                'condition': 'if date in snapshot_dates',
                'action': 'set to None instead of fixed content'
            },
            'construction_to_supervision_mapping': {
                'A10_construction': 'A11:J13_supervision',  # 施工項目 → 施工內容區域
                'A14_construction': 'A15:J17_supervision',  # 材料管理 → 材料內容區域
                'A16+A17_construction': 'A19:J21_supervision'  # 人員機具 → 人員機具區域
            }
        }
        
        # 分析日期特殊性
        date_analysis = {}
        for target_date in self.target_dates:
            date_obj = datetime.strptime(target_date, '%Y-%m-%d').date()
            
            # 檢查是否為快照日期
            is_snapshot = self._is_snapshot_date(target_date)
            
            # 檢查星期幾
            weekday = date_obj.strftime('%A')
            weekday_chinese = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][date_obj.weekday()]
            
            date_analysis[target_date] = {
                'is_snapshot': is_snapshot,
                'weekday': weekday,
                'weekday_chinese': weekday_chinese,
                'special_handling_required': is_snapshot,
                'conversion_strategy': 'snapshot_mode' if is_snapshot else 'standard_mode'
            }
        
        conversion_logic['date_analysis'] = date_analysis
        
        print(f"  📋 標準映射欄位: {len(conversion_logic['standard_mapping']['direct_copy'])} 個")
        print(f"  🔢 計算欄位: {len(conversion_logic['standard_mapping']['calculated_fields'])} 個")
        print(f"  📝 動態內容欄位: {len(conversion_logic['standard_mapping']['dynamic_content'])} 個")
        
        return conversion_logic
    
    def _analyze_snapshot_logic(self) -> Dict[str, Any]:
        """分析快照處理邏輯"""
        
        print("📸 分析快照處理邏輯...")
        
        snapshot_logic = {
            'core_principle': '快照變動後的資料格變動問題',
            'affected_cells': self.snapshot_logic['affected_cells'],
            'processing_steps': [
                '1. 讀取資料庫判斷是否快照日期',
                '2. 填入完整資料但略過快照影響格',
                '3. 動態插入快照資料到合併儲存格區域',
                '4. 比對資料驗證處理結果'
            ],
            'conditional_logic': {
                'if_snapshot_date': {
                    'A13': None,  # 原本的固定標題變成None
                    'A17': None,  # 原本的固定標題變成None
                    'A25': None,  # 原本的固定標題變成None
                    'fill_strategy': 'use_merged_cell_areas'
                },
                'if_normal_date': {
                    'A13': '二、監督依照設計圖說及核定施工圖說施工...',
                    'A17': '三、查核材料規格及品質...',
                    'A25': '五、其他約定監造事項...',
                    'fill_strategy': 'preserve_fixed_content'
                }
            },
            'merged_cell_mapping': self.snapshot_logic['supervision_target']
        }
        
        # 分析每個目標日期的快照狀態
        for target_date in self.target_dates:
            is_snapshot = self._is_snapshot_date(target_date)
            snapshot_logic[f'{target_date}_status'] = {
                'is_snapshot': is_snapshot,
                'processing_mode': 'snapshot_mode' if is_snapshot else 'standard_mode',
                'affected_cells_handling': 'set_to_none' if is_snapshot else 'keep_fixed_content'
            }
        
        print(f"  📸 快照影響儲存格: {len(snapshot_logic['affected_cells'])} 個")
        print(f"  🔄 處理步驟: {len(snapshot_logic['processing_steps'])} 步")
        
        return snapshot_logic
    
    def _is_snapshot_date(self, date_str: str) -> bool:
        """判斷是否為快照日期"""
        # 基於現有系統的快照日期定義
        snapshot_dates = ['2024-02-01', '2024-02-15', '2024-02-29']
        
        # 2022年11月的日期不在現有快照日期中，但可能有特殊邏輯
        # 這裡需要根據實際業務邏輯判斷
        return date_str in snapshot_dates
    
    def _generate_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """生成處置建議"""
        
        print("💡 生成處置建議...")
        
        recommendations = []
        
        # 基於資料庫狀態的建議
        if analysis_results.get('database_status', {}).get('has_target_dates', False):
            recommendations.append("✅ 資料庫中有目標日期資料，可直接使用現有轉換邏輯")
        else:
            recommendations.append("⚠️ 資料庫中缺少目標日期資料，需要先載入檔案到資料庫")
        
        # 基於檔案系統狀態的建議
        file_status = analysis_results.get('file_system_status', {})
        if file_status.get('nov_2022_files'):
            recommendations.append("📁 檔案系統中有2022年11月檔案，建議使用Enhanced Excel Parser載入")
        else:
            recommendations.append("❌ 檔案系統中缺少2022年11月檔案，需要確認檔案位置")
        
        # 基於轉換邏輯的建議
        recommendations.extend([
            "🔄 使用分步驟處理邏輯：讀取→基礎填入→快照處理→驗證",
            "📸 針對快照日期使用條件式填入邏輯",
            "🎯 使用現有的Construction-Supervision Converter模組",
            "✅ 遵循快照處理核心洞察文檔的邏輯"
        ])
        
        # 具體實施建議
        recommendations.extend([
            "🛠️ 實施步驟：",
            "  1. 使用Enhanced Excel Parser載入2022年11月檔案",
            "  2. 更新資料庫with complete_cell_data表格",
            "  3. 使用Construction-Supervision Converter執行轉換",
            "  4. 應用快照處理邏輯處理特殊儲存格",
            "  5. 使用Snapshot Comparison Validator驗證結果"
        ])
        
        print(f"  💡 生成建議: {len(recommendations)} 條")
        
        return recommendations
    
    def save_analysis_report(self, analysis_results: Dict[str, Any]) -> str:
        """儲存分析報告"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"excel_report_converter/output/construction_nov2022_logic_analysis_{timestamp}.json"
        
        # 確保輸出目錄存在
        Path(report_file).parent.mkdir(parents=True, exist_ok=True)
        
        # 儲存JSON報告
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, ensure_ascii=False, indent=2)
        
        print(f"📄 分析報告已儲存: {Path(report_file).name}")
        
        return report_file
    
    def print_summary(self, analysis_results: Dict[str, Any]):
        """列印分析摘要"""
        
        print("\n" + "=" * 60)
        print("📋 營造日報表2022年11月7、8、9日處置轉換邏輯分析摘要")
        print("=" * 60)
        
        # 資料庫狀態
        db_status = analysis_results.get('database_status', {})
        print(f"📊 資料庫狀態:")
        print(f"  目標日期資料: {'✅ 有' if db_status.get('has_target_dates') else '❌ 無'}")
        print(f"  營造檔案總數: {db_status.get('total_construction_files', 0)} 個")
        print(f"  可用日期範圍: {len(db_status.get('available_date_range', []))} 個")
        
        # 檔案系統狀態
        file_status = analysis_results.get('file_system_status', {})
        print(f"\n📁 檔案系統狀態:")
        print(f"  2022年11月檔案: {len(file_status.get('nov_2022_files', []))} 個")
        print(f"  相關月份檔案: {len(file_status.get('related_files', []))} 個月份")
        
        # 轉換邏輯
        conversion = analysis_results.get('conversion_logic', {})
        print(f"\n🔄 轉換邏輯:")
        if 'date_analysis' in conversion:
            for date, info in conversion['date_analysis'].items():
                print(f"  {date}: {info['conversion_strategy']} ({'快照模式' if info['is_snapshot'] else '標準模式'})")
        
        # 建議
        recommendations = analysis_results.get('recommendations', [])
        print(f"\n💡 處置建議 ({len(recommendations)} 條):")
        for i, rec in enumerate(recommendations[:5], 1):  # 顯示前5條
            print(f"  {i}. {rec}")
        
        if len(recommendations) > 5:
            print(f"  ... 還有 {len(recommendations) - 5} 條建議")

def main():
    """主函數"""
    
    print("🚀 啟動營造日報表2022年11月處置轉換邏輯分析器")
    print("使用MCP工具進行深度分析")
    print("=" * 60)
    
    analyzer = ConstructionNov2022LogicAnalyzer()
    
    try:
        # 執行分析
        analysis_results = analyzer.analyze_construction_dates_logic()
        
        # 儲存報告
        report_file = analyzer.save_analysis_report(analysis_results)
        
        # 列印摘要
        analyzer.print_summary(analysis_results)
        
        print(f"\n✅ 分析完成！")
        print(f"📄 詳細報告: {Path(report_file).name}")
        
        return analysis_results
        
    except Exception as e:
        print(f"❌ 分析失敗: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    main()