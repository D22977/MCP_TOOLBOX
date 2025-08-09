"""
範本管理器
處理報表範本的載入、解析、註冊和匹配
"""

import os
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

import openpyxl
from openpyxl.styles import Font, Fill, Border

from database.models import DatabaseManager, ReportTemplate


class TemplateManager:
    """範本管理器"""
    
    def __init__(self, db_manager: DatabaseManager, templates_dir: str = "templates"):
        self.db_manager = db_manager
        self.templates_dir = Path(templates_dir)
        self.templates_dir.mkdir(exist_ok=True)
        self.template_model = ReportTemplate(db_manager)
    
    def load_template(self, template_path: str, report_type: str) -> Dict[str, Any]:
        """載入範本檔案並解析結構"""
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"範本檔案不存在: {template_path}")
        
        try:
            # 載入 Excel 檔案
            workbook = openpyxl.load_workbook(template_path, data_only=False)
            
            # 計算檔案雜湊
            template_hash = self._calculate_file_hash(template_path)
            
            # 解析範本結構
            template_structure = self.parse_template_structure(workbook, report_type)
            
            return {
                'template_name': os.path.basename(template_path),
                'template_path': template_path,
                'template_hash': template_hash,
                'report_type': report_type,
                'template_structure': template_structure,
                'field_positions': self._extract_field_positions(template_structure),
                'style_template': self._extract_style_template(template_structure)
            }
            
        except Exception as e:
            raise Exception(f"載入範本檔案失敗: {str(e)}")
    
    def parse_template_structure(self, workbook: openpyxl.Workbook, report_type: str) -> Dict[str, Any]:
        """解析範本結構"""
        sheets_data = []
        
        for idx, sheet_name in enumerate(workbook.sheetnames):
            sheet = workbook[sheet_name]
            
            # 檢查是否為封面（週報表和月報表的第一個分頁）
            is_cover = (report_type in ['weekly', 'monthly'] and idx == 0)
            
            # 擷取儲存格資料和樣式
            cell_data = {}
            field_positions = {}
            
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value is not None:
                        cell_ref = f"{cell.column_letter}{cell.row}"
                        cell_value = str(cell.value).strip()
                        
                        # 記錄儲存格資料和樣式
                        cell_data[cell_ref] = {
                            'value': cell_value,
                            'font': self._extract_font_info(cell.font),
                            'fill': self._extract_fill_info(cell.fill),
                            'border': self._extract_border_info(cell.border),
                            'alignment': {
                                'horizontal': cell.alignment.horizontal,
                                'vertical': cell.alignment.vertical,
                                'wrap_text': cell.alignment.wrap_text
                            }
                        }
                        
                        # 識別關鍵欄位位置
                        if self._is_key_field(cell_value):
                            field_positions[cell_value] = cell_ref
            
            sheets_data.append({
                'sheet_name': sheet_name,
                'sheet_index': idx,
                'is_cover': is_cover,
                'cell_data': cell_data,
                'field_positions': field_positions,
                'dimensions': {
                    'max_row': sheet.max_row,
                    'max_column': sheet.max_column
                }
            })
        
        return {
            'filename': workbook.properties.title or 'template',
            'report_type': report_type,
            'sheets': sheets_data,
            'total_sheets': len(sheets_data)
        }
    
    def register_template(self, template_info: Dict[str, Any]) -> int:
        """註冊範本到資料庫"""
        try:
            # 檢查是否已存在相同雜湊的範本
            existing_templates = self.template_model.get_all_active()
            for template in existing_templates:
                if (template.get('template_hash') == template_info.get('template_hash') and 
                    template.get('report_type') == template_info.get('report_type')):
                    return template['id']  # 返回現有範本 ID
            
            # 建立新範本記錄
            template_id = self.template_model.create(template_info)
            
            return template_id
            
        except Exception as e:
            raise Exception(f"註冊範本失敗: {str(e)}")
    
    def find_matching_template(self, report_type: str) -> Optional[Dict[str, Any]]:
        """尋找匹配的範本"""
        return self.template_model.get_by_type(report_type)
    
    def get_all_templates(self) -> List[Dict[str, Any]]:
        """獲取所有活躍範本"""
        return self.template_model.get_all_active()
    
    def _calculate_file_hash(self, filepath: str) -> str:
        """計算檔案雜湊值"""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _extract_field_positions(self, template_structure: Dict[str, Any]) -> Dict[str, str]:
        """擷取關鍵欄位位置"""
        field_positions = {}
        
        for sheet in template_structure.get('sheets', []):
            if not sheet.get('is_cover', False):  # 跳過封面
                sheet_positions = sheet.get('field_positions', {})
                field_positions.update(sheet_positions)
        
        return field_positions
    
    def _extract_style_template(self, template_structure: Dict[str, Any]) -> Dict[str, Any]:
        """擷取樣式範本"""
        style_template = {}
        
        for sheet in template_structure.get('sheets', []):
            if not sheet.get('is_cover', False):  # 跳過封面
                sheet_name = sheet.get('sheet_name')
                style_template[sheet_name] = {
                    'cell_styles': sheet.get('cell_data', {}),
                    'dimensions': sheet.get('dimensions', {})
                }
        
        return style_template
    
    def _extract_font_info(self, font: Font) -> Dict[str, Any]:
        """擷取字體資訊"""
        return {
            'name': font.name,
            'size': font.size,
            'bold': font.bold,
            'italic': font.italic,
            'underline': font.underline,
            'color': str(font.color.rgb) if font.color and hasattr(font.color, 'rgb') else None
        }
    
    def _extract_fill_info(self, fill: Fill) -> Dict[str, Any]:
        """擷取填充資訊"""
        return {
            'pattern_type': fill.patternType,
            'fg_color': str(fill.fgColor.rgb) if fill.fgColor and hasattr(fill.fgColor, 'rgb') else None,
            'bg_color': str(fill.bgColor.rgb) if fill.bgColor and hasattr(fill.bgColor, 'rgb') else None
        }
    
    def _extract_border_info(self, border: Border) -> Dict[str, Any]:
        """擷取邊框資訊"""
        return {
            'top': str(border.top.style) if border.top else None,
            'bottom': str(border.bottom.style) if border.bottom else None,
            'left': str(border.left.style) if border.left else None,
            'right': str(border.right.style) if border.right else None
        }
    
    def _is_key_field(self, cell_value: str) -> bool:
        """判斷是否為關鍵欄位"""
        key_fields = [
            '填報日期', '填報人員', '工地負責人',
            '完工日期', '實際花費', '報表日期',
            '日期', '負責人', '花費', '成本',
            '工程', '項目', '進度'
        ]
        
        cell_value_lower = cell_value.lower()
        for field in key_fields:
            if field in cell_value or field.lower() in cell_value_lower:
                return True
        
        return False