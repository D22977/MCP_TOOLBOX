#!/usr/bin/env python3
"""
比對資料庫中相同日期的營造和監造日報表快照資料
分析轉換邏輯
"""

import sqlite3
import json
from datetime import date
from collections import defaultdict

class ConstructionSupervisionComparator:
    """營造監造快照比對器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.comparison_results = {}
    
    def compare_snapshots_by_date(self, target_date: str = "2024-02-01"):
        """比對指定日期的營造和監造快照"""
        
        print(f"🔍 比對 {target_date} 的營造和監造快照資料")
        print("=" * 60)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            date_obj = date.fromisoformat(target_date)
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[date_obj.weekday()]
            sheet_name = f"{target_date}({weekday})"
            
            print(f"📅 目標工作表: {sheet_name}")
            
            # 獲取營造資料 (c)
            print(f"\n📋 獲取營造資料...")
            construction_data = self._get_sheet_data(cursor, sheet_name, '%(c)%')
            
            # 獲取監造資料 (i)
            print(f"📋 獲取監造資料...")
            supervision_data = self._get_sheet_data(cursor, sheet_name, '%(i)%')
            
            # 比對分析
            print(f"\n🔍 開始比對分析...")
            comparison = self._analyze_data_mapping(construction_data, supervision_data, sheet_name)
            
            # 儲存結果
            self.comparison_results[target_date] = comparison
            
            # 顯示結果
            self._display_comparison_results(comparison, target_date)
            
            conn.close()
            
        except Exception as e:
            print(f"❌ 比對失敗: {e}")
    
    def _get_sheet_data(self, cursor, sheet_name: str, file_pattern: str):
        """獲取指定工作表的資料"""
        
        cursor.execute("""
            SELECT cell_address, cell_value, file_name
            FROM complete_cell_data 
            WHERE sheet_name = ? 
            AND file_name LIKE ?
            AND cell_value IS NOT NULL
            AND cell_value != ''
            ORDER BY cell_address
        """, (sheet_name, file_pattern))
        
        rows = cursor.fetchall()
        
        data = {}
        file_info = None
        
        for cell_address, cell_value, file_name in rows:
            data[cell_address] = cell_value
            if not file_info:
                file_info = file_name
        
        print(f"  📁 檔案: {file_info}")
        print(f"  📊 資料筆數: {len(data)}")
        
        return {
            'file_name': file_info,
            'data': data,
            'cell_count': len(data)
        }
    
    def _analyze_data_mapping(self, construction_data, supervision_data, sheet_name):
        """分析營造監造資料映射關係"""
        
        comparison = {
            'sheet_name': sheet_name,
            'construction_file': construction_data.get('file_name'),
            'supervision_file': supervision_data.get('file_name'),
            'construction_cells': construction_data.get('cell_count', 0),
            'supervision_cells': supervision_data.get('cell_count', 0),
            'exact_matches': [],
            'value_differences': [],
            'construction_only': [],
            'supervision_only': [],
            'potential_mappings': [],
            'key_field_analysis': {}
        }
        
        const_data = construction_data.get('data', {})
        super_data = supervision_data.get('data', {})
        
        # 找出所有儲存格位置
        all_cells = set(const_data.keys()) | set(super_data.keys())
        
        print(f"  🔍 分析 {len(all_cells)} 個儲存格位置...")
        
        for cell in sorted(all_cells):
            const_value = const_data.get(cell)
            super_value = super_data.get(cell)
            
            if const_value and super_value:
                if const_value == super_value:
                    comparison['exact_matches'].append({
                        'cell': cell,
                        'value': const_value
                    })
                else:
                    comparison['value_differences'].append({
                        'cell': cell,
                        'construction': const_value,
                        'supervision': super_value
                    })
            elif const_value and not super_value:
                comparison['construction_only'].append({
                    'cell': cell,
                    'value': const_value
                })
            elif super_value and not const_value:
                comparison['supervision_only'].append({
                    'cell': cell,
                    'value': super_value
                })
        
        # 分析關鍵欄位
        self._analyze_key_fields(comparison, const_data, super_data)
        
        # 尋找潛在映射關係
        self._find_potential_mappings(comparison, const_data, super_data)
        
        return comparison
    
    def _analyze_key_fields(self, comparison, const_data, super_data):
        """分析關鍵欄位"""
        
        # 定義關鍵欄位
        key_fields = {
            'A1': '報表標題',
            'A3': '天氣',
            'A4': '工程名稱',
            'B3': '天氣詳細',
            'B4': '工程名稱詳細',
            'B5': '契約工期',
            'B6': '變更次數',
            'D6': '已執行天數',
            'G3': '填報日期',
            'G4': '工程地點',
            'H5': '預定完工日期',
            'A13': '監督內容',
            'A17': '查核內容',
            'A25': '其他事項'
        }
        
        analysis = {}
        
        for cell, description in key_fields.items():
            const_value = const_data.get(cell)
            super_value = super_data.get(cell)
            
            analysis[cell] = {
                'description': description,
                'construction': const_value,
                'supervision': super_value,
                'status': 'missing' if not const_value and not super_value else
                         'exact_match' if const_value == super_value else
                         'different' if const_value and super_value else
                         'construction_only' if const_value else
                         'supervision_only'
            }
        
        comparison['key_field_analysis'] = analysis
    
    def _find_potential_mappings(self, comparison, const_data, super_data):
        """尋找潛在的資料映射關係"""
        
        # 基於內容相似度尋找映射
        const_values = {v: k for k, v in const_data.items() if v}
        super_values = {v: k for k, v in super_data.items() if v}
        
        mappings = []
        
        for const_value, const_cell in const_values.items():
            if const_value in super_values:
                super_cell = super_values[const_value]
                if const_cell != super_cell:
                    mappings.append({
                        'construction_cell': const_cell,
                        'supervision_cell': super_cell,
                        'value': const_value,
                        'mapping_type': 'exact_value_different_cell'
                    })
        
        comparison['potential_mappings'] = mappings
    
    def _display_comparison_results(self, comparison, target_date):
        """顯示比對結果"""
        
        print(f"\n📊 {target_date} 比對結果摘要:")
        print(f"  營造檔案: {comparison['construction_file']}")
        print(f"  監造檔案: {comparison['supervision_file']}")
        print(f"  營造儲存格數: {comparison['construction_cells']}")
        print(f"  監造儲存格數: {comparison['supervision_cells']}")
        
        print(f"\n✅ 完全相同 ({len(comparison['exact_matches'])} 個):")
        for match in comparison['exact_matches'][:5]:  # 只顯示前5個
            print(f"  {match['cell']}: {match['value'][:50]}...")
        
        print(f"\n🔄 值不同 ({len(comparison['value_differences'])} 個):")
        for diff in comparison['value_differences'][:5]:  # 只顯示前5個
            print(f"  {diff['cell']}:")
            print(f"    營造: {diff['construction'][:50]}...")
            print(f"    監造: {diff['supervision'][:50]}...")
        
        print(f"\n📋 關鍵欄位分析:")
        for cell, info in comparison['key_field_analysis'].items():
            if info['status'] != 'missing':
                print(f"  {cell} ({info['description']}): {info['status']}")
                if info['status'] == 'different':
                    print(f"    營造: {info['construction'][:30]}...")
                    print(f"    監造: {info['supervision'][:30]}...")
        
        print(f"\n🔗 潛在映射關係 ({len(comparison['potential_mappings'])} 個):")
        for mapping in comparison['potential_mappings'][:3]:
            print(f"  {mapping['construction_cell']} → {mapping['supervision_cell']}")
            print(f"    值: {mapping['value'][:50]}...")
    
    def compare_multiple_dates(self):
        """比對多個日期的快照"""
        
        print("🔍 比對多個日期的營造監造快照")
        print("=" * 60)
        
        # 測試日期（包含快照日期）
        test_dates = [
            "2024-02-01",  # 快照日期
            "2024-02-02",  # 一般日期
            "2024-02-15",  # 快照日期
            "2024-02-16"   # 一般日期
        ]
        
        for target_date in test_dates:
            print(f"\n{'='*20} {target_date} {'='*20}")
            self.compare_snapshots_by_date(target_date)
        
        # 分析快照vs一般日期的差異
        self._analyze_snapshot_patterns()
    
    def _analyze_snapshot_patterns(self):
        """分析快照模式"""
        
        print(f"\n🎯 快照模式分析")
        print("=" * 40)
        
        snapshot_dates = ["2024-02-01", "2024-02-15"]
        normal_dates = ["2024-02-02", "2024-02-16"]
        
        # 比較快照日期和一般日期的差異
        for snapshot_date in snapshot_dates:
            if snapshot_date in self.comparison_results:
                snapshot_result = self.comparison_results[snapshot_date]
                print(f"\n📸 快照日期 {snapshot_date}:")
                
                # 檢查A13, A17, A25的狀態
                key_cells = ['A13', 'A17', 'A25']
                for cell in key_cells:
                    if cell in snapshot_result['key_field_analysis']:
                        analysis = snapshot_result['key_field_analysis'][cell]
                        print(f"  {cell}: {analysis['status']}")
                        if analysis['construction']:
                            print(f"    營造: {analysis['construction'][:50]}...")
                        if analysis['supervision']:
                            print(f"    監造: {analysis['supervision'][:50]}...")
        
        print(f"\n💡 轉換邏輯建議:")
        print(f"  1. 快照日期的A13, A17, A25可能需要特殊處理")
        print(f"  2. 營造→監造轉換時需要考慮快照機制")
        print(f"  3. 相同儲存格位置的資料可能有不同的處理邏輯")

def main():
    """主函數"""
    
    print("🔍 營造監造快照資料比對分析")
    print("=" * 60)
    
    comparator = ConstructionSupervisionComparator()
    
    # 比對多個日期
    comparator.compare_multiple_dates()
    
    print(f"\n🎯 分析完成！")
    print(f"這些比對結果將幫助我們理解營造→監造的轉換邏輯")

if __name__ == '__main__':
    main()