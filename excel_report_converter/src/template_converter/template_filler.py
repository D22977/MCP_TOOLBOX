#!/usr/bin/env python3
"""
範本填充器
使用OpenPyXL填充監造日報空白範本
"""

import os
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from .data_models import SupervisionData, ConversionConfig, TemplateError

class TemplateFiller:
    """範本填充器"""
    
    def __init__(self, config: ConversionConfig):
        self.config = config
        self.placeholder_mappings = self._create_placeholder_mappings()
        print("📄 範本填充器已初始化")
    
    def _create_placeholder_mappings(self) -> Dict[str, str]:
        """建立占位符對應關係"""
        
        return {
            '[PROJECT_NAME]': 'project_name',
            '[SUPERVISION_UNIT]': 'supervision_unit', 
            '[REPORT_DATE]': 'report_date',
            '[PROJECT_LOCATION]': 'project_location',
            '[CONTRACT_PERIOD]': 'contract_period',
            '[START_DATE]': 'start_date',
            '[PLANNED_END_DATE]': 'planned_end_date',
            '[SUPERVISION_PROGRESS]': 'supervision_progress',
            '[SUPERVISION_CONTENT]': 'supervision_content',
            '[QUALITY_CONTROL]': 'quality_control',
            '[SAFETY_CONTROL]': 'safety_control',
            '[SUPERVISOR_NAME]': 'supervisor_name',
            '[SIGNATURE_DATE]': 'signature_date'
        }
    
    def fill_template(self, supervision_data: SupervisionData, output_filename: str) -> str:
        """填充範本並儲存"""
        
        print(f"    📄 載入範本: {Path(self.config.template_path).name}")
        
        # 檢查範本是否存在
        if not os.path.exists(self.config.template_path):
            # 如果範本不存在，建立一個基本範本
            print(f"    ⚠️ 範本不存在，建立基本範本")
            self._create_basic_template()
        
        try:
            # 載入範本
            workbook = load_workbook(self.config.template_path)
            worksheet = workbook.active
            
            # 執行占位符替換
            replacements_made = self._replace_placeholders(worksheet, supervision_data)
            
            # 應用格式化
            self._apply_formatting(worksheet)
            
            # 儲存結果
            output_path = os.path.join(self.config.output_directory, output_filename)
            workbook.save(output_path)
            
            print(f"    ✅ 範本填充完成: {replacements_made} 個占位符")
            print(f"    💾 儲存至: {output_filename}")
            
            return output_path
            
        except Exception as e:
            raise TemplateError(f"範本填充失敗: {str(e)}", "TEMPLATE_FILL_FAILED")
    
    def _create_basic_template(self):
        """建立基本監造日報範本"""
        
        # 確保範本目錄存在
        template_dir = os.path.dirname(self.config.template_path)
        os.makedirs(template_dir, exist_ok=True)
        
        # 建立新的工作簿
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "監造日報"
        
        # 設定列寬
        column_widths = [12, 15, 12, 15, 12, 15, 12, 15, 12, 15]
        for i, width in enumerate(column_widths, 1):
            worksheet.column_dimensions[chr(64 + i)].width = width
        
        # 建立基本結構
        self._setup_basic_structure(worksheet)
        
        # 儲存範本
        workbook.save(self.config.template_path)
        print(f"    📄 基本範本已建立: {self.config.template_path}")
    
    def _setup_basic_structure(self, worksheet):
        """設定基本結構"""
        
        # 標題
        worksheet.merge_cells('A1:J1')
        worksheet['A1'] = '公共工程監造報表'
        worksheet['A1'].font = Font(name='Microsoft JhengHei', size=16, bold=True)
        worksheet['A1'].alignment = Alignment(horizontal='center', vertical='center')
        
        # 基本資訊區域
        info_rows = [
            (3, 'A3', '工程名稱:', 'B3:E3', '[PROJECT_NAME]', 'F3', '填報日期:', 'G3:J3', '[REPORT_DATE]'),
            (4, 'A4', '監造單位:', 'B4:E4', '[SUPERVISION_UNIT]', 'F4', '工程地點:', 'G4:J4', '[PROJECT_LOCATION]'),
            (5, 'A5', '契約工期:', 'B5:E5', '[CONTRACT_PERIOD]', 'F5', '開工日期:', 'G5:J5', '[START_DATE]'),
            (6, 'A6', '預定完工:', 'B6:E6', '[PLANNED_END_DATE]', 'F6', '監造進度:', 'G6:J6', '[SUPERVISION_PROGRESS]')
        ]
        
        for row_data in info_rows:
            row_num, label_cell, label_text, data_range, data_placeholder, label_cell2, label_text2, data_range2, data_placeholder2 = row_data
            
            # 左側
            worksheet[label_cell] = label_text
            worksheet[label_cell].font = Font(name='Microsoft JhengHei', size=11, bold=True)
            worksheet.merge_cells(data_range)
            worksheet[data_range.split(':')[0]] = data_placeholder
            
            # 右側
            worksheet[label_cell2] = label_text2
            worksheet[label_cell2].font = Font(name='Microsoft JhengHei', size=11, bold=True)
            worksheet.merge_cells(data_range2)
            worksheet[data_range2.split(':')[0]] = data_placeholder2
        
        # 監造內容區域
        worksheet.merge_cells('A8:J8')
        worksheet['A8'] = '監造內容'
        worksheet['A8'].font = Font(name='Microsoft JhengHei', size=12, bold=True)
        worksheet['A8'].alignment = Alignment(horizontal='center', vertical='center')
        worksheet['A8'].fill = PatternFill(start_color='E6E6FA', end_color='E6E6FA', fill_type='solid')
        
        # 監造內容詳細區域 (9-18行)
        for row in range(9, 19):
            worksheet.merge_cells(f'A{row}:J{row}')
            worksheet[f'A{row}'] = '[SUPERVISION_CONTENT]'
            worksheet.row_dimensions[row].height = 25
        
        # 品質管制區域
        worksheet.merge_cells('A19:J19')
        worksheet['A19'] = '品質管制'
        worksheet['A19'].font = Font(name='Microsoft JhengHei', size=12, bold=True)
        worksheet['A19'].alignment = Alignment(horizontal='center', vertical='center')
        worksheet['A19'].fill = PatternFill(start_color='F0F8FF', end_color='F0F8FF', fill_type='solid')
        
        # 品質管制詳細區域 (20-24行)
        for row in range(20, 25):
            worksheet.merge_cells(f'A{row}:J{row}')
            worksheet[f'A{row}'] = '[QUALITY_CONTROL]'
            worksheet.row_dimensions[row].height = 25
        
        # 安全管制區域
        worksheet.merge_cells('A25:J25')
        worksheet['A25'] = '安全管制'
        worksheet['A25'].font = Font(name='Microsoft JhengHei', size=12, bold=True)
        worksheet['A25'].alignment = Alignment(horizontal='center', vertical='center')
        worksheet['A25'].fill = PatternFill(start_color='F5F5DC', end_color='F5F5DC', fill_type='solid')
        
        # 安全管制詳細區域 (26-30行)
        for row in range(26, 31):
            worksheet.merge_cells(f'A{row}:J{row}')
            worksheet[f'A{row}'] = '[SAFETY_CONTROL]'
            worksheet.row_dimensions[row].height = 25
        
        # 簽名區域
        worksheet['A32'] = '監造工程師:'
        worksheet['A32'].font = Font(name='Microsoft JhengHei', size=11, bold=True)
        worksheet.merge_cells('B32:E32')
        worksheet['B32'] = '[SUPERVISOR_NAME]'
        
        worksheet['F32'] = '簽名日期:'
        worksheet['F32'].font = Font(name='Microsoft JhengHei', size=11, bold=True)
        worksheet.merge_cells('G32:J32')
        worksheet['G32'] = '[SIGNATURE_DATE]'
    
    def _replace_placeholders(self, worksheet, supervision_data: SupervisionData) -> int:
        """替換占位符"""
        
        replacements_made = 0
        
        # 遍歷所有儲存格
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    original_value = cell.value
                    new_value = original_value
                    
                    # 檢查每個占位符
                    for placeholder, field_name in self.placeholder_mappings.items():
                        if placeholder in new_value:
                            # 獲取對應的資料值
                            data_value = getattr(supervision_data, field_name, "")
                            
                            # 處理空值
                            if not data_value:
                                data_value = self._get_default_value(field_name)
                            
                            # 替換占位符
                            new_value = new_value.replace(placeholder, str(data_value))
                            replacements_made += 1
                    
                    # 如果有變更，更新儲存格
                    if new_value != original_value:
                        cell.value = new_value
        
        return replacements_made
    
    def _get_default_value(self, field_name: str) -> str:
        """獲取欄位的預設值"""
        
        defaults = {
            'project_name': '工程名稱待填入',
            'supervision_unit': '監造單位待填入',
            'report_date': datetime.now().strftime('%Y/%m/%d'),
            'project_location': '工程地點待填入',
            'contract_period': '契約工期待確認',
            'start_date': '開工日期待確認',
            'planned_end_date': '預定完工日期待確認',
            'supervision_progress': '監造進度待確認',
            'supervision_content': '監造內容待填入',
            'quality_control': '品質管制項目待確認',
            'safety_control': '安全管制項目待確認',
            'supervisor_name': '監造工程師待填入',
            'signature_date': datetime.now().strftime('%Y/%m/%d')
        }
        
        return defaults.get(field_name, '待填入')
    
    def _apply_formatting(self, worksheet):
        """應用格式化"""
        
        # 設定基本字體
        default_font = Font(name='Microsoft JhengHei', size=11)
        
        # 設定邊框
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # 應用格式到所有有內容的儲存格
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value:
                    if not cell.font or cell.font == Font():
                        cell.font = default_font
                    
                    # 為資料儲存格添加邊框
                    if not cell.border or cell.border == Border():
                        cell.border = thin_border
                    
                    # 設定對齊方式
                    if not cell.alignment or cell.alignment == Alignment():
                        if cell.row == 1:  # 標題置中
                            cell.alignment = Alignment(horizontal='center', vertical='center')
                        else:
                            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    
    def create_template_from_existing(self, source_file: str, output_template_path: str) -> str:
        """從現有檔案建立範本"""
        
        print(f"📄 從現有檔案建立範本: {Path(source_file).name}")
        
        try:
            # 載入來源檔案
            workbook = load_workbook(source_file)
            worksheet = workbook.active
            
            # 識別並替換資料為占位符
            self._convert_data_to_placeholders(worksheet)
            
            # 儲存為範本
            workbook.save(output_template_path)
            
            print(f"    ✅ 範本已建立: {Path(output_template_path).name}")
            return output_template_path
            
        except Exception as e:
            raise TemplateError(f"範本建立失敗: {str(e)}", "TEMPLATE_CREATE_FAILED")
    
    def _convert_data_to_placeholders(self, worksheet):
        """將資料轉換為占位符"""
        
        # 定義需要轉換為占位符的模式
        conversion_patterns = {
            r'海軍.*工程': '[PROJECT_NAME]',
            r'\d{4}/\d{2}/\d{2}': '[REPORT_DATE]',
            r'.*工程顧問.*': '[SUPERVISION_UNIT]',
            r'連江縣.*': '[PROJECT_LOCATION]',
            r'\d+天': '[CONTRACT_PERIOD]',
            r'\d+\.?\d*%': '[SUPERVISION_PROGRESS]'
        }
        
        import re
        
        for row in worksheet.iter_rows():
            for cell in row:
                if cell.value and isinstance(cell.value, str):
                    cell_value = cell.value
                    
                    # 檢查是否符合轉換模式
                    for pattern, placeholder in conversion_patterns.items():
                        if re.search(pattern, cell_value):
                            cell.value = placeholder
                            break

def main():
    """主函數 - 測試範本填充"""
    
    print("🚀 範本填充器測試")
    print("=" * 40)
    
    # 建立測試配置
    config = ConversionConfig()
    filler = TemplateFiller(config)
    
    # 建立測試資料
    test_data = SupervisionData(
        project_name="海軍馬祖基地指揮部住辦大樓新建工程",
        supervision_unit="○○工程顧問公司",
        report_date="2024/02/15",
        project_location="連江縣南竿鄉",
        contract_period="730天",
        start_date="2021/12/01",
        planned_end_date="2023/12/31",
        supervision_progress="85.5%",
        supervision_content="監造檢查: 結構體施工進度正常，品質符合規範要求。",
        quality_control="• 混凝土強度檢測合格\n• 鋼筋綁紮檢查通過",
        safety_control="• 安全防護設施完善\n• 人員安全教育確實執行",
        supervisor_name="王○○ 技師",
        signature_date="2024/02/15"
    )
    
    try:
        # 執行範本填充
        output_path = filler.fill_template(test_data, "test_supervision_report.xlsx")
        print(f"✅ 測試成功!")
        print(f"  輸出檔案: {output_path}")
        
    except Exception as e:
        print(f"❌ 測試失敗: {e}")

if __name__ == '__main__':
    main()