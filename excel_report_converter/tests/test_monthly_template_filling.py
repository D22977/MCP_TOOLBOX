#!/usr/bin/env python3
"""
測試單月日報表範本填充
目標：填入一個月份的日報表，然後與原檔案比對建立變數模型
"""

import sqlite3
import openpyxl
from openpyxl import Workbook
import calendar
from datetime import datetime, date
from pathlib import Path
import os

class MonthlyTemplateFiller:
    """單月範本填充器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # 測試參數
        self.test_year = 2024
        self.test_month = 2  # 2024年2月
        
    def generate_monthly_supervision_report(self):
        """生成單月監造日報表"""
        
        print(f"🚀 開始生成 {self.test_year}年{self.test_month}月 監造日報表")
        print("=" * 60)
        
        # 1. 計算當月天數
        days_in_month = calendar.monthrange(self.test_year, self.test_month)[1]
        print(f"📅 {self.test_year}年{self.test_month}月共 {days_in_month} 天")
        
        # 2. 建立新工作簿
        workbook = Workbook()
        workbook.remove(workbook.active)  # 移除預設工作表
        
        # 3. 為每一天建立工作表
        for day in range(1, days_in_month + 1):
            target_date = date(self.test_year, self.test_month, day)
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            
            print(f"  📋 處理 {sheet_name}")
            
            # 建立工作表
            worksheet = workbook.create_sheet(title=sheet_name)
            
            # 填充該日期的資料
            self._fill_single_day_template(worksheet, target_date)
        
        # 4. 儲存檔案
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"測試_監造日報表_{self.test_year}年{self.test_month:02d}月_{timestamp}.xlsx"
        output_path = self.output_dir / output_filename
        
        workbook.save(output_path)
        
        print(f"✅ 單月監造日報表生成完成")
        print(f"📁 檔案位置: {output_path}")
        print(f"📊 包含 {days_in_month} 個工作表")
        
        return str(output_path)
    
    def _fill_single_day_template(self, worksheet, target_date: date):
        """填充單日範本"""
        
        # 1. 從資料庫提取該日期的監造資料
        supervision_data = self._extract_supervision_data(target_date)
        
        if not supervision_data:
            print(f"    ⚠️ 找不到 {target_date} 的監造資料，使用預設範本")
            self._create_blank_template(worksheet, target_date)
            return
        
        # 2. 填充基本範本結構
        self._create_basic_structure(worksheet)
        
        # 3. 填入變動資料
        filled_cells = self._fill_variable_data(worksheet, supervision_data, target_date)
        
        print(f"    ✅ 填入 {filled_cells} 個變動儲存格")
    
    def _extract_supervision_data(self, target_date: date) -> dict:
        """從資料庫提取監造資料"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 查詢該日期的監造資料
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            
            cursor.execute('''
                SELECT cell_address, cell_value, font_info, fill_info, 
                       border_info, alignment_info, is_merged, merge_range
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                ORDER BY cell_address
            ''', (sheet_name,))
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                return None
            
            # 轉換為字典格式
            data = {}
            for row in results:
                cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged, merge_range = row
                data[cell_address] = {
                    'value': cell_value,
                    'font_info': font_info,
                    'fill_info': fill_info,
                    'border_info': border_info,
                    'alignment_info': alignment_info,
                    'is_merged': is_merged,
                    'merge_range': merge_range
                }
            
            return data
            
        except Exception as e:
            print(f"    ❌ 資料庫查詢失敗: {e}")
            return None
    
    def _create_basic_structure(self, worksheet):
        """建立基本範本結構"""
        
        # A1: 報表標題
        worksheet['A1'] = '公共工程監造報表'
        worksheet['A1'].font = openpyxl.styles.Font(name='Microsoft JhengHei', size=16, bold=True)
        worksheet['A1'].alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
        
        # 基本資訊區域 (固定內容)
        basic_info = {
            'A3': '工程名稱：',
            'A4': '監造單位：', 
            'A5': '契約工期：',
            'F3': '填報日期：',
            'F4': '工程地點：',
            'F5': '開工日期：'
        }
        
        for cell_addr, value in basic_info.items():
            worksheet[cell_addr] = value
            worksheet[cell_addr].font = openpyxl.styles.Font(name='Microsoft JhengHei', size=11, bold=True)
    
    def _fill_variable_data(self, worksheet, supervision_data: dict, target_date: date) -> int:
        """填入變動資料"""
        
        filled_cells = 0
        
        # 基於實際資料的變動儲存格映射
        # 先從最常變動的開始：日期相關
        variable_mappings = {
            # 日期相關 (天天變)
            'H5': target_date.strftime('%Y年%m月%d日'),  # 填報日期
            
            # 從資料庫提取的其他變動資料
            'B3': self._extract_project_name(supervision_data),  # 工程名稱
            'B4': self._extract_supervision_unit(supervision_data),  # 監造單位
            'G4': self._extract_project_location(supervision_data),  # 工程地點
        }
        
        # 填入變動資料
        for cell_addr, value in variable_mappings.items():
            if value:
                try:
                    worksheet[cell_addr] = value
                    filled_cells += 1
                except Exception as e:
                    print(f"      ⚠️ 無法填入 {cell_addr}: {e}")
        
        # 填入從資料庫提取的其他內容
        for cell_addr, cell_data in supervision_data.items():
            if cell_addr not in variable_mappings and cell_data['value']:
                try:
                    worksheet[cell_addr] = cell_data['value']
                    filled_cells += 1
                except Exception as e:
                    continue
        
        return filled_cells
    
    def _extract_project_name(self, data: dict) -> str:
        """提取工程名稱"""
        # 從資料中尋找工程名稱
        for cell_addr, cell_data in data.items():
            if cell_data['value'] and '海軍' in str(cell_data['value']) and '工程' in str(cell_data['value']):
                return str(cell_data['value'])
        return "海軍馬祖基地指揮部住辦大樓新建工程"
    
    def _extract_supervision_unit(self, data: dict) -> str:
        """提取監造單位"""
        # 從資料中尋找監造單位
        for cell_addr, cell_data in data.items():
            if cell_data['value'] and ('監造' in str(cell_data['value']) or '顧問' in str(cell_data['value'])):
                return str(cell_data['value'])
        return "監造單位"
    
    def _extract_project_location(self, data: dict) -> str:
        """提取工程地點"""
        # 從資料中尋找地點資訊
        for cell_addr, cell_data in data.items():
            if cell_data['value'] and ('連江' in str(cell_data['value']) or '馬祖' in str(cell_data['value'])):
                return str(cell_data['value'])
        return "連江縣南竿鄉"
    
    def _create_blank_template(self, worksheet, target_date: date):
        """建立空白範本"""
        
        self._create_basic_structure(worksheet)
        
        # 填入基本的日期資訊
        worksheet['H5'] = target_date.strftime('%Y年%m月%d日')
        worksheet['B3'] = "海軍馬祖基地指揮部住辦大樓新建工程"
        worksheet['B4'] = "監造單位"
        worksheet['G4'] = "連江縣南竿鄉"
    
    def _get_weekday_chinese(self, target_date: date) -> str:
        """獲取中文星期"""
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        return weekdays[target_date.weekday()]
    
    def compare_with_original(self, generated_file: str):
        """與原始檔案比對"""
        
        print(f"\n🔍 開始與原始檔案比對...")
        
        # 尋找原始監造日報表檔案
        original_file = self._find_original_supervision_file()
        
        if not original_file:
            print("❌ 找不到原始監造日報表檔案")
            return
        
        print(f"📁 原始檔案: {Path(original_file).name}")
        print(f"📁 生成檔案: {Path(generated_file).name}")
        
        # 載入兩個檔案進行比對
        try:
            original_wb = openpyxl.load_workbook(original_file)
            generated_wb = openpyxl.load_workbook(generated_file)
            
            # 比對第一個工作表作為範例
            original_ws = original_wb.worksheets[0]
            generated_ws = generated_wb.worksheets[0]
            
            print(f"\n📊 比對工作表: {original_ws.title} vs {generated_ws.title}")
            
            matches = 0
            differences = 0
            
            # 逐儲存格比對
            for row in range(1, 21):  # 比對前20行
                for col in range(1, 11):  # 比對前10列
                    cell_addr = openpyxl.utils.get_column_letter(col) + str(row)
                    
                    original_value = original_ws[cell_addr].value
                    generated_value = generated_ws[cell_addr].value
                    
                    if original_value == generated_value:
                        matches += 1
                    else:
                        differences += 1
                        if differences <= 10:  # 只顯示前10個差異
                            print(f"  ❌ {cell_addr}: 原始='{original_value}' | 生成='{generated_value}'")
            
            similarity = matches / (matches + differences) * 100 if (matches + differences) > 0 else 0
            
            print(f"\n📈 比對結果:")
            print(f"  ✅ 匹配: {matches} 個儲存格")
            print(f"  ❌ 差異: {differences} 個儲存格")
            print(f"  📊 相似度: {similarity:.1f}%")
            
            original_wb.close()
            generated_wb.close()
            
        except Exception as e:
            print(f"❌ 比對失敗: {e}")
    
    def _find_original_supervision_file(self) -> str:
        """尋找原始監造日報表檔案"""
        
        # 可能的檔案位置
        possible_paths = [
            "excel_report_converter/file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            "file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        return None

def main():
    """主函數"""
    
    print("🚀 單月範本填充測試")
    print("目標：建立填入變數的模型")
    print("=" * 60)
    
    filler = MonthlyTemplateFiller()
    
    # 1. 生成單月監造日報表
    generated_file = filler.generate_monthly_supervision_report()
    
    # 2. 與原始檔案比對
    filler.compare_with_original(generated_file)
    
    print(f"\n🎯 下一步：")
    print(f"  1. 檢查生成的檔案: {generated_file}")
    print(f"  2. 分析比對結果，建立變數填入模型")
    print(f"  3. 根據比對結果優化變數映射")

if __name__ == '__main__':
    main()