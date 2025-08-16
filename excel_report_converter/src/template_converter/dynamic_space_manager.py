#!/usr/bin/env python3
"""
動態預留空間管理器
解決A10區域動態內容插入時A17, A25位置移動的問題
核心策略：預留空間 + 固定位置
"""

import sqlite3
import openpyxl
from datetime import date
from typing import Dict, List, Any, Tuple
import json

class DynamicSpaceManager:
    """動態空間管理器"""
    
    def __init__(self, db_path: str = "excel_report_converter/excel_reports.db"):
        self.db_path = db_path
        
        # 核心參數
        self.reserved_rows = 150      # 預留150列空間
        self.content_start_row = 10   # A10開始插入內容
        self.safety_margin = 50       # 安全係數50列
        
        # 固定位置計算
        self.original_positions = {
            'A17': 17,
            'A25': 25
        }
        
        # 預留空間後的新位置
        self.reserved_positions = {
            'A17': self.content_start_row + self.reserved_rows,      # A160
            'A25': self.content_start_row + self.reserved_rows + 8   # A168
        }
        
        print(f"🏗️ 動態空間管理器初始化")
        print(f"  預留空間: {self.reserved_rows} 列")
        print(f"  內容區域: A{self.content_start_row} - A{self.content_start_row + self.reserved_rows - 1}")
        print(f"  A17新位置: A{self.reserved_positions['A17']}")
        print(f"  A25新位置: A{self.reserved_positions['A25']}")
    
    def analyze_construction_data_size(self, target_date: date) -> int:
        """分析營造資料的實際大小"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[target_date.weekday()]
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({weekday})"
            
            # 查詢營造資料的行數
            cursor.execute("""
                SELECT COUNT(*) as row_count
                FROM complete_cell_data 
                WHERE file_name LIKE '%(c)%' 
                AND sheet_name = ?
                AND cell_address LIKE 'A%'
                AND CAST(SUBSTR(cell_address, 2) AS INTEGER) >= 10
                AND cell_value IS NOT NULL
                AND cell_value != ''
            """, (sheet_name,))
            
            result = cursor.fetchone()
            row_count = result[0] if result else 0
            
            conn.close()
            
            print(f"  📊 {sheet_name} 營造資料行數: {row_count}")
            return row_count
            
        except Exception as e:
            print(f"  ❌ 分析營造資料大小失敗: {e}")
            return 0
    
    def create_template_with_reserved_space(self, template_date: str, is_snapshot: bool = False) -> openpyxl.Workbook:
        """創建預留空間的範本"""
        
        print(f"🏗️ 創建預留空間範本 (基於 {template_date})")
        
        # 1. 從資料庫載入基礎範本
        base_template = self._load_template_from_database(template_date)
        
        if not base_template:
            print(f"  ❌ 無法載入範本: {template_date}")
            return None
        
        # 2. 插入預留空間
        self._insert_reserved_space(base_template)
        
        # 3. 重新定位固定內容
        self._relocate_fixed_content(base_template, is_snapshot)
        
        print(f"  ✅ 預留空間範本創建完成")
        return base_template
    
    def _load_template_from_database(self, template_date: str) -> openpyxl.Workbook:
        """從資料庫載入範本"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            date_obj = date.fromisoformat(template_date)
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[date_obj.weekday()]
            sheet_name = f"{template_date}({weekday})"
            
            # 查詢範本資料
            cursor.execute("""
                SELECT cell_address, cell_value, font_info, fill_info, 
                       border_info, alignment_info, is_merged, merge_range
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                ORDER BY 
                    CAST(SUBSTR(cell_address, 2) AS INTEGER),
                    SUBSTR(cell_address, 1, 1)
            """, (sheet_name,))\n            
            template_data = cursor.fetchall()
            conn.close()
            
            if not template_data:
                return None
            
            # 創建工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_name
            
            # 填入範本資料
            for row in template_data:
                cell_address = row[0]
                cell_value = row[1]
                font_info = json.loads(row[2]) if row[2] else {}
                fill_info = json.loads(row[3]) if row[3] else {}
                border_info = json.loads(row[4]) if row[4] else {}
                alignment_info = json.loads(row[5]) if row[5] else {}
                
                # 設定儲存格值
                ws[cell_address].value = cell_value
                
                # 應用格式
                self._apply_cell_format(ws[cell_address], font_info, fill_info, border_info, alignment_info)
            
            print(f"  📊 載入範本資料: {len(template_data)} 個儲存格")
            return wb
            
        except Exception as e:
            print(f"  ❌ 載入範本失敗: {e}")
            return None
    
    def _apply_cell_format(self, cell, font_info, fill_info, border_info, alignment_info):
        """應用儲存格格式"""
        
        try:
            # 字體
            if font_info:
                cell.font = openpyxl.styles.Font(
                    name=font_info.get('name', 'Microsoft JhengHei'),
                    size=font_info.get('size', 11),
                    bold=font_info.get('bold', False),
                    italic=font_info.get('italic', False)
                )
            
            # 對齊
            if alignment_info:
                cell.alignment = openpyxl.styles.Alignment(
                    horizontal=alignment_info.get('horizontal', 'left'),
                    vertical=alignment_info.get('vertical', 'top'),
                    wrap_text=alignment_info.get('wrap_text', False)
                )
            
            # 邊框
            if border_info:
                cell.border = openpyxl.styles.Border(
                    left=openpyxl.styles.Side(style=border_info.get('left_style')),
                    right=openpyxl.styles.Side(style=border_info.get('right_style')),
                    top=openpyxl.styles.Side(style=border_info.get('top_style')),
                    bottom=openpyxl.styles.Side(style=border_info.get('bottom_style'))
                )
            
            # 填充
            if fill_info and fill_info.get('start_color'):
                cell.fill = openpyxl.styles.PatternFill(
                    fill_type='solid',
                    start_color=fill_info.get('start_color', 'FFFFFF')
                )
                
        except Exception as e:
            # 忽略格式錯誤
            pass
    
    def _insert_reserved_space(self, workbook: openpyxl.Workbook):
        """插入預留空間"""
        
        ws = workbook.active
        
        # 在第10行後插入150個空白行
        ws.insert_rows(self.content_start_row, self.reserved_rows)
        
        print(f"  📏 插入 {self.reserved_rows} 個預留空間列")
    
    def _relocate_fixed_content(self, workbook: openpyxl.Workbook, is_snapshot: bool):
        """重新定位固定內容"""
        
        ws = workbook.active
        
        # A17, A25的內容根據快照狀態設定
        if is_snapshot:
            # 快照：A17, A25 = None
            ws[f'A{self.reserved_positions["A17"]}'].value = None
            ws[f'A{self.reserved_positions["A25"]}'].value = None
            print(f"  📸 快照模式: A{self.reserved_positions['A17']}, A{self.reserved_positions['A25']} = None")
        else:
            # 一般：A17, A25 = 固定內容
            ws[f'A{self.reserved_positions["A17"]}'].value = "三、查核材料規格及品質(含約定之檢驗停留點、材料設備管制及檢（試）驗等抽驗情形)："
            ws[f'A{self.reserved_positions["A25"]}'].value = "五、其他約定監造事項（含重要事項紀錄、主辦機關指示及通知廠商辦理事項等）："
            print(f"  📋 一般模式: A{self.reserved_positions['A17']}, A{self.reserved_positions['A25']} = 固定內容")
    
    def fill_construction_data_safely(self, workbook: openpyxl.Workbook, construction_data: List[str]) -> int:
        """安全填入營造資料到預留空間"""
        
        ws = workbook.active
        current_row = self.content_start_row
        filled_rows = 0
        
        print(f"🔄 填入營造資料到預留空間")
        print(f"  資料筆數: {len(construction_data)}")
        print(f"  可用空間: A{self.content_start_row} - A{self.content_start_row + self.reserved_rows - 1}")
        
        for data_item in construction_data:
            if current_row < self.content_start_row + self.reserved_rows:
                ws[f'A{current_row}'].value = data_item
                current_row += 1
                filled_rows += 1
            else:
                print(f"  ⚠️ 資料超出預留空間，停止填入")
                break
        
        print(f"  ✅ 成功填入 {filled_rows} 列資料")
        return filled_rows
    
    def cleanup_empty_space(self, workbook: openpyxl.Workbook, used_rows: int) -> Dict[str, int]:
        """清理多餘的空白空間"""
        
        ws = workbook.active
        
        # 計算需要刪除的空白列
        last_data_row = self.content_start_row + used_rows - 1
        first_empty_row = last_data_row + 1
        last_empty_row = self.content_start_row + self.reserved_rows - 1
        
        empty_rows_count = last_empty_row - first_empty_row + 1
        
        if empty_rows_count > 0:
            print(f"🧹 清理多餘空白空間")
            print(f"  刪除範圍: A{first_empty_row} - A{last_empty_row} ({empty_rows_count} 列)")
            
            # 刪除空白列
            ws.delete_rows(first_empty_row, empty_rows_count)
            
            # 計算新的固定位置
            new_positions = {
                'A17': last_data_row + 1,
                'A25': last_data_row + 9
            }
            
            print(f"  ✅ A17新位置: A{new_positions['A17']}")
            print(f"  ✅ A25新位置: A{new_positions['A25']}")
            
            return new_positions
        else:
            print(f"  ℹ️ 無需清理，空間使用完整")
            return self.reserved_positions
    
    def get_optimal_reserved_space(self, target_dates: List[date]) -> int:
        """獲取最佳預留空間大小"""
        
        max_rows = 0
        
        for target_date in target_dates:
            rows = self.analyze_construction_data_size(target_date)
            max_rows = max(max_rows, rows)
        
        # 加上安全係數
        optimal_space = max_rows + self.safety_margin
        
        print(f"📊 最佳預留空間分析:")
        print(f"  最大資料行數: {max_rows}")
        print(f"  安全係數: {self.safety_margin}")
        print(f"  建議預留空間: {optimal_space}")
        
        return optimal_space

def main():
    """測試動態空間管理器"""
    
    print("🧪 測試動態空間管理器")
    print("=" * 50)
    
    manager = DynamicSpaceManager()
    
    # 測試分析營造資料大小
    test_date = date(2024, 2, 1)
    data_size = manager.analyze_construction_data_size(test_date)
    
    # 測試創建預留空間範本
    template = manager.create_template_with_reserved_space("2024-02-01", is_snapshot=True)
    
    if template:
        # 測試填入資料
        test_data = [f"測試資料 {i}" for i in range(1, 21)]  # 20筆測試資料
        filled_rows = manager.fill_construction_data_safely(template, test_data)
        
        # 測試清理空間
        new_positions = manager.cleanup_empty_space(template, filled_rows)
        
        # 儲存測試結果
        output_file = "excel_report_converter/output/動態空間管理測試.xlsx"
        template.save(output_file)
        
        print(f"\n✅ 測試完成！")
        print(f"📁 測試檔案: {output_file}")
    else:
        print(f"\n❌ 測試失敗：無法創建範本")

if __name__ == "__main__":
    main()