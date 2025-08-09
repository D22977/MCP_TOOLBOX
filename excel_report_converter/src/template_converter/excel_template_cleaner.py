#!/usr/bin/env python3
"""
Excel範本清理器 - 基於現有檔案清空變數資料
遵循AI憲法：不重造輪子，充分利用現有程式碼
"""

import sys
import os
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import openpyxl
from openpyxl.styles import Font, Fill, Border, Alignment, PatternFill, Side
from openpyxl.utils import get_column_letter
from pathlib import Path
import shutil

sys.path.append('.')
sys.path.append('..')

class ExcelTemplateCleaner:
    """Excel範本清理器 - 從現有檔案清空變數資料"""
    
    def __init__(self, db_manager=None):
        self.db_manager = db_manager
        self.fixed_content_keywords = [
            '建築物施工日誌', '表報編號', '本日天氣', '填報日期', '工程名稱',
            '承攬廠商名稱', '工地負責人', '監工簽名', '施工項目', '品質管制',
            '安全管制', '環境保護', '特殊事項', '備註', '監造單位', '監造工程師',
            '公共工程監造報表', '監造日期', '監造項目', '監造結果', '改善建議',
            '工程進度', '品質檢查', '安全檢查', '環保檢查'
        ]
        
    def clean_excel_to_template(self, source_file: str, output_file: str = None, 
                               cleaning_mode: str = "smart") -> Dict[str, Any]:
        """從現有Excel檔案清空變數資料，生成範本"""
        
        print(f"🧹 Excel範本清理器")
        print(f"📄 來源檔案: {source_file}")
        print(f"🎯 清理模式: {cleaning_mode}")
        
        if not os.path.exists(source_file):
            return {'error': f'來源檔案不存在: {source_file}'}
        
        if not output_file:
            base_name = Path(source_file).stem
            output_file = f"templates/{base_name}_template.xlsx"
        
        # 確保輸出目錄存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        result = {
            'source_file': source_file,
            'output_file': output_file,
            'cleaning_mode': cleaning_mode,
            'sheets_processed': 0,
            'cells_total': 0,
            'cells_kept': 0,
            'cells_cleared': 0,
            'processing_time': 0,
            'sheet_details': []
        }
        
        start_time = datetime.now()
        
        try:
            # 複製原檔案作為基礎
            shutil.copy2(source_file, output_file)
            print(f"  📋 已複製原檔案到: {output_file}")
            
            # 開啟工作簿進行清理
            workbook = openpyxl.load_workbook(output_file)
            
            # 處理每個工作表
            for sheet_name in workbook.sheetnames:
                sheet_result = self._clean_worksheet(
                    workbook[sheet_name], 
                    sheet_name, 
                    cleaning_mode
                )
                
                result['sheet_details'].append(sheet_result)
                result['sheets_processed'] += 1
                result['cells_total'] += sheet_result['cells_total']
                result['cells_kept'] += sheet_result['cells_kept']
                result['cells_cleared'] += sheet_result['cells_cleared']
            
            # 儲存清理後的範本
            workbook.save(output_file)
            
            end_time = datetime.now()
            result['processing_time'] = (end_time - start_time).total_seconds()
            
            print(f"  ✅ 範本清理完成")
            print(f"  📊 處理 {result['sheets_processed']} 工作表")
            print(f"  📋 總儲存格: {result['cells_total']}")
            print(f"  ✅ 保留: {result['cells_kept']}")
            print(f"  🧹 清空: {result['cells_cleared']}")
            print(f"  ⏱️ 處理時間: {result['processing_time']:.2f}秒")
            print(f"  💾 範本儲存至: {output_file}")
            
            return result
            
        except Exception as e:
            error_msg = f"範本清理失敗: {str(e)}"
            print(f"  ❌ {error_msg}")
            return {'error': error_msg}
    
    def _clean_worksheet(self, worksheet, sheet_name: str, 
                        cleaning_mode: str) -> Dict[str, Any]:
        """清理單個工作表"""
        
        print(f"    📄 處理工作表: {sheet_name}")
        
        sheet_result = {
            'sheet_name': sheet_name,
            'cells_total': 0,
            'cells_kept': 0,
            'cells_cleared': 0,
            'fixed_content_found': [],
            'variable_content_cleared': []
        }
        
        # 遍歷所有有值的儲存格
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    sheet_result['cells_total'] += 1
                    
                    # 判斷是否為固定內容
                    if self._is_fixed_content(cell.value, cleaning_mode):
                        # 保留固定內容
                        sheet_result['cells_kept'] += 1
                        sheet_result['fixed_content_found'].append({
                            'address': cell.coordinate,
                            'value': str(cell.value)[:50]  # 限制長度
                        })
                    else:
                        # 清空變數內容
                        original_value = cell.value
                        cell.value = None  # 清空內容但保留格式
                        
                        sheet_result['cells_cleared'] += 1
                        sheet_result['variable_content_cleared'].append({
                            'address': cell.coordinate,
                            'original_value': str(original_value)[:50]
                        })
        
        print(f"      📊 {sheet_result['cells_total']} 儲存格 "
              f"(保留 {sheet_result['cells_kept']}, "
              f"清空 {sheet_result['cells_cleared']})")
        
        return sheet_result
    
    def _is_fixed_content(self, value: Any, cleaning_mode: str) -> bool:
        """判斷是否為固定內容（應該保留）"""
        
        if not value or str(value).strip() == '':
            return False
        
        value_str = str(value).strip()
        
        # 根據清理模式調整判斷邏輯
        if cleaning_mode == "conservative":
            # 保守模式：更多內容被視為固定
            return self._is_fixed_conservative(value_str)
        elif cleaning_mode == "aggressive":
            # 激進模式：更少內容被視為固定
            return self._is_fixed_aggressive(value_str)
        else:  # smart mode
            # 智能模式：平衡判斷
            return self._is_fixed_smart(value_str)
    
    def _is_fixed_conservative(self, value_str: str) -> bool:
        """保守模式：傾向保留更多內容"""
        
        # 包含固定關鍵字
        for keyword in self.fixed_content_keywords:
            if keyword in value_str:
                return True
        
        # 短文字（可能是標籤）
        if len(value_str) <= 15:
            return True
        
        # 包含冒號（標籤格式）
        if '：' in value_str or ':' in value_str:
            return True
        
        # 純中文且較短（可能是標題）
        if len(value_str) <= 20 and all('\u4e00' <= char <= '\u9fff' for char in value_str if char.isalpha()):
            return True
        
        return False
    
    def _is_fixed_aggressive(self, value_str: str) -> bool:
        """激進模式：只保留明確的固定內容"""
        
        # 只保留明確的固定關鍵字
        for keyword in self.fixed_content_keywords:
            if keyword == value_str or value_str.startswith(keyword):
                return True
        
        # 純標籤格式（單個詞加冒號）
        if value_str.endswith('：') or value_str.endswith(':'):
            if len(value_str.replace('：', '').replace(':', '')) <= 8:
                return True
        
        return False
    
    def _is_fixed_smart(self, value_str: str) -> bool:
        """智能模式：平衡的固定內容判斷"""
        
        # 包含固定關鍵字
        for keyword in self.fixed_content_keywords:
            if keyword in value_str:
                return True
        
        # 標籤格式
        if '：' in value_str or ':' in value_str:
            # 但排除明顯的變數內容
            if not self._contains_variable_patterns(value_str):
                return True
        
        # 短標題文字
        if len(value_str) <= 10 and not self._contains_variable_patterns(value_str):
            return True
        
        # 表格標題行常見格式
        title_patterns = ['項目', '內容', '說明', '備註', '日期', '時間', '姓名', '簽名']
        if any(pattern in value_str for pattern in title_patterns):
            if len(value_str) <= 15:
                return True
        
        return False
    
    def _contains_variable_patterns(self, value_str: str) -> bool:
        """檢查是否包含變數內容的模式"""
        
        import re
        
        # 日期模式
        date_patterns = [
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',  # 2024-01-01
            r'\d{3}年\d{1,2}月\d{1,2}日',     # 113年1月1日
            r'\d{1,2}/\d{1,2}/\d{4}',        # 1/1/2024
        ]
        
        for pattern in date_patterns:
            if re.search(pattern, value_str):
                return True
        
        # 數字模式
        number_patterns = [
            r'\d+%',           # 百分比
            r'\d+\.\d+',       # 小數
            r'\d{4,}',         # 長數字
        ]
        
        for pattern in number_patterns:
            if re.search(pattern, value_str):
                return True
        
        # 天氣模式
        if re.search(r'上午：.*下午：', value_str):
            return True
        
        # 長文字描述（可能是變數內容）
        if len(value_str) > 30:
            return True
        
        return False

def main():
    """測試範本清理器"""
    print("🧪 測試Excel範本清理器")
    
    from src.database.database_manager import DatabaseManager
    
    db_manager = DatabaseManager("excel_reports.db")
    cleaner = ExcelTemplateCleaner(db_manager)
    
    # 測試單檔清理
    test_files = [
        "2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "2024-01-01~2024-01-31(s)_海軍馬祖基地指揮部住辦大樓新建工程.xlsx"
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n🧹 測試清理: {test_file}")
            
            result = cleaner.clean_excel_to_template(
                test_file,
                f"templates/{Path(test_file).stem}_clean_template.xlsx",
                "smart"
            )
            
            if 'error' not in result:
                print(f"✅ 清理成功!")
                print(f"  📊 清空比例: {result['cells_cleared']}/{result['cells_total']} "
                      f"({result['cells_cleared']/result['cells_total']*100:.1f}%)")
            else:
                print(f"❌ 清理失敗: {result['error']}")
            
            break
    else:
        print("⚠️ 找不到測試檔案")

if __name__ == '__main__':
    main()