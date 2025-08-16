#!/usr/bin/env python3
"""
分析111年12月17-19日營造日報表處置轉換邏輯
重新讀取資料並分析正確的日期範圍
"""

import sqlite3
import openpyxl
from pathlib import Path
from datetime import date

class ConstructionDec2022LogicAnalyzer:
    """111年12月17-19日營造日報表處置轉換邏輯分析器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # 目標日期：111年12月17-19日 (2022-12-17~19)
        self.target_dates = ["2022-12-17", "2022-12-18", "2022-12-19"]
        
        # 檔案路徑
        self.construction_files_path = Path("excel_report_converter/file_convert/營造日周月報表")
        
        # 快照日期（用於比較）
        self.known_snapshot_dates = ["2024-02-01", "2024-02-15", "2024-02-29"]
        
    def analyze_dec_2022_logic(self):
        """分析111年12月17-19日的處置轉換邏輯"""
        
        print(f"🔍 分析111年12月17-19日營造日報表處置轉換邏輯")
        print("=" * 60)
        
        analysis_results = {
            'target_dates': self.target_dates,
            'database_analysis': {},
            'file_system_analysis': {},
            'conversion_logic': {},
            'recommendations': []
        }
        
        # 1. 重新檢查資料庫
        print("📊 重新檢查資料庫資料...")
        analysis_results['database_analysis'] = self._analyze_database_for_dec_2022()
        
        # 2. 檢查檔案系統
        print("📁 檢查111.12目錄檔案...")
        analysis_results['file_system_analysis'] = self._analyze_file_system_dec_2022()
        
        # 3. 分析轉換邏輯
        print("🔄 分析轉換邏輯...")
        analysis_results['conversion_logic'] = self._analyze_conversion_logic_dec_2022()
        
        # 4. 生成建議
        print("💡 生成處置建議...")
        analysis_results['recommendations'] = self._generate_recommendations_dec_2022(analysis_results)
        
        return analysis_results
    
    def _analyze_database_for_dec_2022(self) -> dict:
        """重新分析資料庫中的111年12月資料"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 檢查111年12月的所有資料
            cursor.execute("""
                SELECT DISTINCT sheet_name, file_name, COUNT(*) as cell_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%'
                AND (sheet_name LIKE '%2022-12-%' OR file_name LIKE '%2022%12%')
                GROUP BY sheet_name, file_name
                ORDER BY sheet_name
            """)
            
            dec_2022_data = cursor.fetchall()
            
            # 檢查特定日期17-19日
            target_sheets = []
            for target_date in self.target_dates:
                cursor.execute("""
                    SELECT sheet_name, file_name, COUNT(*) as cell_count
                    FROM complete_cell_data 
                    WHERE file_name LIKE '%(c)%'
                    AND sheet_name LIKE ?
                    GROUP BY sheet_name, file_name
                """, (f'%{target_date}%',))
                
                date_data = cursor.fetchall()
                if date_data:
                    target_sheets.extend(date_data)
            
            conn.close()
            
            result = {
                'dec_2022_total': len(dec_2022_data),
                'dec_2022_sheets': [{'sheet': sheet, 'file': file, 'cells': count} 
                                   for sheet, file, count in dec_2022_data],
                'target_dates_found': len(target_sheets),
                'target_sheets': [{'sheet': sheet, 'file': file, 'cells': count} 
                                 for sheet, file, count in target_sheets]
            }
            
            print(f"  📋 111年12月總資料: {result['dec_2022_total']} 個工作表")
            print(f"  🎯 目標日期17-19日: {result['target_dates_found']} 個工作表")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 資料庫分析失敗: {e}")
            return {'error': str(e)}
    
    def _analyze_file_system_dec_2022(self) -> dict:
        """分析111.12目錄的檔案系統"""
        
        try:
            # 檢查111.12目錄
            dec_path = self.construction_files_path / "日報表" / "111.12"
            
            result = {
                'dec_directory_exists': dec_path.exists(),
                'dec_files': [],
                'file_details': []
            }
            
            if dec_path.exists():
                excel_files = list(dec_path.glob("*.xlsx"))
                result['dec_files'] = [f.name for f in excel_files if not f.name.startswith('~$')]
                
                print(f"  📂 111.12目錄存在，Excel檔案: {len(result['dec_files'])} 個")
                
                # 檢查每個檔案的工作表
                for excel_file in excel_files:
                    if not excel_file.name.startswith('~$'):
                        try:
                            wb = openpyxl.load_workbook(excel_file, read_only=True)
                            sheets = wb.sheetnames
                            wb.close()
                            
                            # 檢查是否包含目標日期
                            target_sheets = []
                            for sheet in sheets:
                                for target_date in self.target_dates:
                                    if target_date in sheet:
                                        target_sheets.append(sheet)
                            
                            result['file_details'].append({
                                'file': excel_file.name,
                                'total_sheets': len(sheets),
                                'target_sheets': target_sheets,
                                'has_target_dates': len(target_sheets) > 0
                            })
                            
                            print(f"    📄 {excel_file.name}: {len(sheets)} 工作表, 目標日期: {len(target_sheets)} 個")
                            
                        except Exception as e:
                            print(f"    ❌ 無法讀取 {excel_file.name}: {e}")
            else:
                print(f"  ❌ 111.12目錄不存在")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 檔案系統分析失敗: {e}")
            return {'error': str(e)}
    
    def _analyze_conversion_logic_dec_2022(self) -> dict:
        """分析111年12月17-19日的轉換邏輯"""
        
        conversion_logic = {
            'date_analysis': {},
            'snapshot_status': {},
            'conversion_strategy': {}
        }
        
        for target_date in self.target_dates:
            # 解析日期
            date_obj = date.fromisoformat(target_date)
            weekday_names = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekday_names[date_obj.weekday()]
            
            # 判斷是否為快照日期
            is_snapshot = target_date in self.known_snapshot_dates
            
            conversion_logic['date_analysis'][target_date] = {
                'date_obj': target_date,
                'weekday': weekday,
                'is_weekend': date_obj.weekday() >= 5,  # 星期六、日
                'is_known_snapshot': is_snapshot
            }
            
            # 快照狀態分析
            conversion_logic['snapshot_status'][target_date] = {
                'is_snapshot_date': is_snapshot,
                'affected_cells': ['A13', 'A17', 'A25'] if is_snapshot else [],
                'processing_mode': 'snapshot_mode' if is_snapshot else 'standard_mode'
            }
            
            # 轉換策略
            if is_snapshot:
                strategy = {
                    'A13': None,  # 快照日期設為None
                    'A17': None,
                    'A25': None,
                    'fill_method': 'merged_cell_areas',
                    'construction_mapping': {
                        'A10': 'A11:J13',  # 施工項目→施工內容區域
                        'A14': 'A15:J17',  # 材料管理→材料內容區域
                        'A16+A17': 'A19:J21'  # 人員機具→人員機具區域
                    }
                }
            else:
                strategy = {
                    'A13': '二、監督依照設計圖說及核定施工圖說施工...',
                    'A17': '三、查核材料規格及品質...',
                    'A25': '五、其他約定監造事項...',
                    'fill_method': 'standard_mapping',
                    'construction_mapping': {
                        'A10': 'A11',  # 施工項目→施工內容
                        'A14': 'A15',  # 材料管理→材料內容
                        'A16+A17': 'A22'  # 人員機具→安全衛生
                    }
                }
            
            conversion_logic['conversion_strategy'][target_date] = strategy
            
            print(f"  📅 {target_date} ({weekday}): {'快照模式' if is_snapshot else '標準模式'}")
        
        return conversion_logic
    
    def _generate_recommendations_dec_2022(self, analysis_results: dict) -> list:
        """生成111年12月17-19日的處置建議"""
        
        recommendations = []
        
        # 基於資料庫分析的建議
        db_analysis = analysis_results.get('database_analysis', {})
        if db_analysis.get('target_dates_found', 0) > 0:
            recommendations.append("✅ 資料庫中已有目標日期資料，可直接進行轉換分析")
        else:
            recommendations.append("⚠️ 資料庫中缺少目標日期資料，需要重新載入111.12檔案")
        
        # 基於檔案系統分析的建議
        file_analysis = analysis_results.get('file_system_analysis', {})
        if file_analysis.get('dec_directory_exists', False):
            has_target_files = any(detail.get('has_target_dates', False) 
                                 for detail in file_analysis.get('file_details', []))
            if has_target_files:
                recommendations.append("📁 檔案系統中有包含目標日期的檔案，建議使用Enhanced Excel Parser重新載入")
            else:
                recommendations.append("❌ 檔案中沒有找到目標日期17-19日的工作表")
        else:
            recommendations.append("❌ 111.12目錄不存在，請確認檔案路徑")
        
        # 基於轉換邏輯的建議
        conversion_logic = analysis_results.get('conversion_logic', {})
        snapshot_count = sum(1 for date_info in conversion_logic.get('snapshot_status', {}).values() 
                           if date_info.get('is_snapshot_date', False))
        
        if snapshot_count > 0:
            recommendations.append(f"📸 {snapshot_count} 個日期為快照日期，需要使用快照處理邏輯")
            recommendations.append("🔄 使用分步驟處理：讀取→基礎填入→快照處理→驗證")
        else:
            recommendations.append("📋 所有日期都是標準模式，使用標準轉換邏輯")
        
        # 具體實施建議
        recommendations.extend([
            "🛠️ 具體實施步驟：",
            "  1. 使用Enhanced Excel Parser重新載入111.12檔案",
            "  2. 確認complete_cell_data表格包含2022-12-17~19資料",
            "  3. 使用Construction-Supervision Converter執行轉換",
            "  4. 根據快照狀態應用對應的處理邏輯",
            "  5. 使用驗證工具確認轉換結果"
        ])
        
        return recommendations
        
        # 第1步：讀取資料庫
        construction_data = self._read_construction_data(test_date)
        if not construction_data:
            print(f"❌ 找不到 {test_date} 的營造資料")
            return False
        
        # 第2步：動態選擇範本（快照範本）
        if not self.snapshot_template.exists():
            print(f"❌ 找不到快照範本: {self.snapshot_template}")
            return False
        
        print(f"📋 使用快照範本: {self.snapshot_template.name}")
        
        # 第3步：填入完整資料但略過快照影響格
        supervision_template = self._load_snapshot_template()
        filled_template = self._fill_basic_data(supervision_template, construction_data, test_date)
        
        # 第4步：動態插入快照資料
        final_template = self._insert_snapshot_data(filled_template, construction_data)
        
        # 第5步：儲存結果
        output_file = self.output_dir / f"快照轉換測試_{test_date}.xlsx"
        final_template.save(output_file)
        
        print(f"💾 轉換結果已儲存: {output_file.name}")
        
        # 第6步：比對驗證
        self._validate_conversion_result(output_file, construction_data, test_date)
        
        return True
    
    def _read_construction_data(self, test_date):
        """讀取營造資料"""
        
        print(f"📊 讀取 {test_date} 的營造資料...")
        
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
                WHERE sheet_name = ? 
                AND file_name LIKE '%(c)%'
                AND cell_value IS NOT NULL
                AND cell_value != ''
                ORDER BY cell_address
            """, (sheet_name,))
            
            rows = cursor.fetchall()
            conn.close()
            
            if not rows:
                return None
            
            construction_data = {}
            for cell_address, cell_value in rows:
                construction_data[cell_address] = cell_value
            
            print(f"  ✅ 讀取到 {len(construction_data)} 個營造資料")
            
            # 顯示關鍵資料
            key_cells = ['A10', 'A14', 'A16', 'A17']
            for cell in key_cells:
                if cell in construction_data:
                    value = str(construction_data[cell])[:50] + "..." if len(str(construction_data[cell])) > 50 else construction_data[cell]
                    print(f"    {cell}: {value}")
            
            return construction_data
            
        except Exception as e:
            print(f"  ❌ 讀取失敗: {e}")
            return None
    
    def _load_snapshot_template(self):
        """載入快照範本"""
        
        print(f"📄 載入快照範本...")
        
        try:
            wb = openpyxl.load_workbook(self.snapshot_template)
            print(f"  ✅ 快照範本載入成功")
            return wb
        except Exception as e:
            print(f"  ❌ 載入失敗: {e}")
            return None
    
    def _fill_basic_data(self, wb, construction_data, test_date):
        """填入基本資料但略過快照影響格"""
        
        print(f"📝 填入基本資料（略過快照影響格）...")
        
        ws = wb.active
        
        # 基本資料映射（非快照影響的格子）
        basic_mappings = {
            'B3': construction_data.get('B3', ''),  # 天氣
            'G3': f"填報日期： {test_date.replace('-', '年', 1).replace('-', '月')}日",  # 日期
            'B5': construction_data.get('B5', ''),  # 契約工期
            'B6': construction_data.get('B6', ''),  # 變更次數
            'D6': construction_data.get('D6', ''),  # 已執行天數
            'H5': construction_data.get('H5', ''),  # 預定完工日期
        }
        
        filled_count = 0
        for cell, value in basic_mappings.items():
            if value:
                try:
                    ws[cell] = value
                    filled_count += 1
                    print(f"    ✅ {cell}: {str(value)[:30]}...")
                except Exception as e:
                    print(f"    ❌ {cell}: 填入失敗 - {e}")
        
        print(f"  📊 基本資料填入完成: {filled_count} 個儲存格")
        
        return wb
    
    def _insert_snapshot_data(self, wb, construction_data):
        """動態插入快照資料"""
        
        print(f"🔄 動態插入快照資料...")
        
        ws = wb.active
        
        # 快照資料映射到合併儲存格區域
        snapshot_mappings = [
            {
                'source': 'A10',
                'target_range': 'A11:J13',
                'description': '施工內容'
            },
            {
                'source': 'A14', 
                'target_range': 'A15:J17',
                'description': '材料管理'
            },
            {
                'source': ['A16', 'A17'],
                'target_range': 'A19:J21', 
                'description': '人員機具'
            }
        ]
        
        for mapping in snapshot_mappings:
            source = mapping['source']
            target_range = mapping['target_range']
            description = mapping['description']
            
            # 獲取源資料
            if isinstance(source, list):
                # 多個源合併
                source_data = []
                for src_cell in source:
                    if src_cell in construction_data:
                        source_data.append(str(construction_data[src_cell]))
                content = '\n'.join(source_data) if source_data else ''
            else:
                # 單個源
                content = construction_data.get(source, '')
            
            if content:
                try:
                    # 填入到合併儲存格的左上角
                    target_cell = target_range.split(':')[0]  # 取A11, A15, A19
                    ws[target_cell] = content
                    print(f"    ✅ {description} ({source} → {target_range}): {str(content)[:30]}...")
                except Exception as e:
                    print(f"    ❌ {description}: 填入失敗 - {e}")
            else:
                print(f"    ⚠️ {description}: 無資料")
        
        print(f"  🔄 快照資料插入完成")
        
        return wb
    
    def _validate_conversion_result(self, output_file, construction_data, test_date):
        """驗證轉換結果"""
        
        print(f"✅ 驗證轉換結果...")
        
        try:
            wb = openpyxl.load_workbook(output_file)
            ws = wb.active
            
            # 檢查關鍵儲存格
            validation_checks = [
                ('A11', '施工內容', construction_data.get('A10')),
                ('A15', '材料管理', construction_data.get('A14')),
                ('A19', '人員機具', construction_data.get('A16')),
                ('G3', '填報日期', test_date),
                ('B3', '天氣', construction_data.get('B3'))
            ]
            
            success_count = 0
            total_count = len(validation_checks)
            
            for cell, description, expected in validation_checks:
                actual = ws[cell].value
                
                if expected and actual:
                    if str(expected) in str(actual) or str(actual) in str(expected):
                        print(f"    ✅ {cell} ({description}): 驗證通過")
                        success_count += 1
                    else:
                        print(f"    ❌ {cell} ({description}): 不匹配")
                        print(f"      期望: {str(expected)[:30]}...")
                        print(f"      實際: {str(actual)[:30]}...")
                elif not expected and not actual:
                    print(f"    ✅ {cell} ({description}): 正確為空")
                    success_count += 1
                else:
                    print(f"    ⚠️ {cell} ({description}): 部分匹配")
            
            success_rate = (success_count / total_count) * 100
            print(f"  📊 驗證結果: {success_count}/{total_count} ({success_rate:.1f}%)")
            
            if success_rate >= 80:
                print(f"  🎯 轉換成功！")
            else:
                print(f"  ⚠️ 轉換需要改進")
            
            wb.close()
            
        except Exception as e:
            print(f"  ❌ 驗證失敗: {e}")

def main():
    """主函數"""
    
    print("🧪 快照營造→監造轉換測試系統")
    print("=" * 60)
    
    tester = SnapshotConstructionToSupervisionTester()
    
    # 測試快照日期
    test_dates = ["2024-02-01", "2024-02-15", "2024-02-29"]
    
    for test_date in test_dates:
        print(f"\n{'='*20} 測試 {test_date} {'='*20}")
        success = tester.test_snapshot_conversion(test_date)
        
        if success:
            print(f"✅ {test_date} 測試完成")
        else:
            print(f"❌ {test_date} 測試失敗")
    
    print(f"\n🎯 所有快照轉換測試完成！")
    print(f"請檢查輸出檔案，驗證動態範本生成策略是否正確")

if __name__ == '__main__':
    main()    def sa
ve_analysis_report(self, analysis_results: dict) -> str:
        """儲存分析報告"""
        
        from datetime import datetime
        import json
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"dec_2022_logic_analysis_{timestamp}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"📄 分析報告已儲存: {report_file.name}")
        return str(report_file)
    
    def print_summary(self, analysis_results: dict):
        """列印分析摘要"""
        
        print("\n" + "=" * 60)
        print("📋 111年12月17-19日營造日報表處置轉換邏輯分析摘要")
        print("=" * 60)
        
        # 目標日期
        print(f"🎯 目標日期: {', '.join(self.target_dates)}")
        
        # 資料庫狀態
        db_analysis = analysis_results.get('database_analysis', {})
        print(f"\n📊 資料庫狀態:")
        print(f"  111年12月總資料: {db_analysis.get('dec_2022_total', 0)} 個工作表")
        print(f"  目標日期17-19日: {db_analysis.get('target_dates_found', 0)} 個工作表")
        
        # 檔案系統狀態
        file_analysis = analysis_results.get('file_system_analysis', {})
        print(f"\n📁 檔案系統狀態:")
        print(f"  111.12目錄: {'✅ 存在' if file_analysis.get('dec_directory_exists') else '❌ 不存在'}")
        print(f"  Excel檔案: {len(file_analysis.get('dec_files', []))} 個")
        
        # 轉換邏輯摘要
        conversion_logic = analysis_results.get('conversion_logic', {})
        print(f"\n🔄 轉換邏輯:")
        for date, info in conversion_logic.get('date_analysis', {}).items():
            mode = '快照模式' if conversion_logic.get('snapshot_status', {}).get(date, {}).get('is_snapshot_date') else '標準模式'
            print(f"  {date} ({info['weekday']}): {mode}")
        
        # 建議摘要
        recommendations = analysis_results.get('recommendations', [])
        print(f"\n💡 處置建議 ({len(recommendations)} 條):")
        for i, rec in enumerate(recommendations[:5], 1):
            print(f"  {i}. {rec}")
        if len(recommendations) > 5:
            print(f"  ... 還有 {len(recommendations) - 5} 條建議")

def main():
    """主函數 - 分析111年12月17-19日營造日報表處置轉換邏輯"""
    
    print("🚀 啟動111年12月17-19日營造日報表處置轉換邏輯分析")
    print("重新讀取資料並分析正確的日期範圍")
    print("=" * 60)
    
    analyzer = ConstructionDec2022LogicAnalyzer()
    
    try:
        # 執行分析
        analysis_results = analyzer.analyze_dec_2022_logic()
        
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