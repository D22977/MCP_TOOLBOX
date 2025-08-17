#!/usr/bin/env python3
"""
比對資料庫中相同日期的營造和監造日報表快照資料
分析轉換邏輯
"""

import sqlite3
import json
from datetime import date
from collections import defaultdict
from pathlib import Path
import sys

# Ensure imports work regardless of CWD
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # excel_report_converter
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.constants import DB_PATH

class ConstructionSupervisionComparator:
    """營造監造快照比對器"""
    
    def __init__(self):
        self.db_path = DB_PATH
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
            
            # 保存結果
            self.comparison_results[target_date] = comparison
            
            # 輸出摘要
            print(f"\n📊 比對摘要：")
            print(f"  完全一致欄位：{len(comparison['exact_matches'])} 個")
            print(f"  不同值欄位：{len(comparison['different_values'])} 個")
            print(f"  只在營造出現：{len(comparison['construction_only'])} 個")
            print(f"  只在監造出現：{len(comparison['supervision_only'])} 個")
            
            # 顯示潛在映射
            if comparison['potential_mappings']:
                print(f"\n🔗 潛在映射關係 ({len(comparison['potential_mappings'])} 個):")
                for mapping in comparison['potential_mappings'][:3]:
                    print(f"  {mapping['construction_cell']} → {mapping['supervision_cell']}")
                    print(f"    值: {mapping['value'][:50]}...")
            
            return comparison
        
        except Exception as e:
            print(f"❌ 比對失敗: {e}")
            return None
        finally:
            try:
                conn.close()
            except:
                pass

    def _get_sheet_data(self, cursor, sheet_name: str, file_pattern: str):
        """讀取指定工作表和文件類型的儲存格資料"""
        query = """
            SELECT cell_address, cell_value
            FROM complete_cell_data
            WHERE sheet_name = ?
              AND file_name LIKE ?
              AND cell_value IS NOT NULL
              AND cell_value != ''
            ORDER BY cell_address
        """
        cursor.execute(query, (sheet_name, file_pattern))
        return cursor.fetchall()

    def _analyze_data_mapping(self, construction_data, supervision_data, sheet_name):
        """基於儲存格內容進行比對並輸出映射分析"""
        const_data = {addr: val for addr, val in construction_data}
        super_data = {addr: val for addr, val in supervision_data}

        comparison = {
            'sheet': sheet_name,
            'exact_matches': [],
            'different_values': [],
            'construction_only': [],
            'supervision_only': [],
            'potential_mappings': [],
        }

        # 逐格比對
        all_keys = set(const_data.keys()) | set(super_data.keys())
        for key in sorted(all_keys):
            cv = const_data.get(key)
            sv = super_data.get(key)
            if cv is not None and sv is not None:
                if str(cv).strip() == str(sv).strip():
                    comparison['exact_matches'].append(key)
                else:
                    comparison['different_values'].append({'cell': key, 'construction': str(cv), 'supervision': str(sv)})
            elif cv is not None:
                comparison['construction_only'].append(key)
            else:
                comparison['supervision_only'].append(key)

        # 尋找潛在的「相同值不同格」映射
        self._find_potential_mappings(comparison, const_data, super_data)
        return comparison

    def _find_potential_mappings(self, comparison, const_data, super_data):
        """尋找相同值但儲存格位置不同的潛在映射"""
        value_to_cells_const = defaultdict(list)
        value_to_cells_super = defaultdict(list)

        for addr, val in const_data.items():
            if val is not None and str(val).strip():
                value_to_cells_const[str(val).strip()].append(addr)
        for addr, val in super_data.items():
            if val is not None and str(val).strip():
                value_to_cells_super[str(val).strip()].append(addr)

        mappings = []
        for value, const_cells in value_to_cells_const.items():
            super_cells = value_to_cells_super.get(value, [])
            for c_cell in const_cells:
                for s_cell in super_cells:
                    if c_cell != s_cell:
                        mappings.append({
                            'value': value,
                            'construction_cell': c_cell,
                            'supervision_cell': s_cell,
                            'mapping_type': 'exact_value_different_cell'
                        })
        comparison['potential_mappings'] = mappings


def main():
    comparator = ConstructionSupervisionComparator()
    comparator.compare_snapshots_by_date("2024-02-01")

if __name__ == '__main__':
    main()
