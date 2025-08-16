#!/usr/bin/env python3
"""
Excel報表列印設定管理模組
統一管理所有報表類型的列印設定
"""
import openpyxl
from typing import Dict, Any, Optional
from pathlib import Path

class PrintSettingsManager:
    """Excel報表列印設定管理器"""
    
    def __init__(self):
        # 定義各種報表類型的標準列印設定
        self.standard_print_settings = {
            'construction_daily': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 78,
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            },
            'construction_weekly': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 100,  # 預設100%
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            },
            'construction_monthly': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 100,  # 預設100%
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            },
            'supervision_daily': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 100,  # 預設100%
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            },
            'supervision_weekly': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 100,  # 預設100%
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            },
            'supervision_monthly': {
                'orientation': 'portrait',
                'paperSize': 9,  # A4
                'scale': 100,  # 預設100%
                'margins': {
                    'top': 0.5,
                    'bottom': 0.5,
                    'left': 0.5,
                    'right': 0.5
                }
            }
        }
    
    def get_print_settings_from_original(self, original_file_path: str) -> Dict[str, Any]:
        """從原始檔案讀取列印設定"""
        
        try:
            if not Path(original_file_path).exists():
                return {}
            
            wb = openpyxl.load_workbook(original_file_path)
            first_sheet = wb[wb.sheetnames[0]]
            
            settings = {
                'print_area': first_sheet.print_area,
                'orientation': first_sheet.page_setup.orientation,
                'paperSize': first_sheet.page_setup.paperSize,
                'scale': first_sheet.page_setup.scale,
                'margins': {
                    'top': first_sheet.page_margins.top,
                    'bottom': first_sheet.page_margins.bottom,
                    'left': first_sheet.page_margins.left,
                    'right': first_sheet.page_margins.right
                }
            }
            
            wb.close()
            return settings
            
        except Exception as e:
            print(f"⚠️ 讀取原始檔案列印設定失敗: {e}")
            return {}
    
    def apply_print_settings(self, worksheet, report_type: str, custom_settings: Optional[Dict] = None):
        """應用列印設定到工作表"""
        
        try:
            # 獲取標準設定
            if report_type in self.standard_print_settings:
                settings = self.standard_print_settings[report_type].copy()
            else:
                # 如果找不到對應類型，使用預設設定
                settings = self.standard_print_settings['construction_daily'].copy()
            
            # 如果有自訂設定，覆蓋標準設定
            if custom_settings:
                settings.update(custom_settings)
            
            # 應用頁面設定
            if 'orientation' in settings:
                worksheet.page_setup.orientation = settings['orientation']
            
            if 'paperSize' in settings and settings['paperSize']:
                worksheet.page_setup.paperSize = settings['paperSize']
            
            if 'scale' in settings and settings['scale']:
                worksheet.page_setup.scale = settings['scale']
            
            # 應用頁邊距
            if 'margins' in settings:
                margins = settings['margins']
                if 'top' in margins:
                    worksheet.page_margins.top = margins['top']
                if 'bottom' in margins:
                    worksheet.page_margins.bottom = margins['bottom']
                if 'left' in margins:
                    worksheet.page_margins.left = margins['left']
                if 'right' in margins:
                    worksheet.page_margins.right = margins['right']
            
            print(f"        📄 應用列印設定: {report_type}")
            print(f"           方向: {settings.get('orientation', 'N/A')}")
            print(f"           縮放: {settings.get('scale', 'N/A')}%")
            
        except Exception as e:
            print(f"        ⚠️ 應用列印設定失敗: {e}")
    
    def detect_report_type(self, file_name: str, sheet_name: str = None) -> str:
        """根據檔案名稱和工作表名稱檢測報表類型"""
        
        file_name_lower = file_name.lower()
        
        # 檢測營造 vs 監造
        if '營造' in file_name or '(c)' in file_name:
            prefix = 'construction'
        elif '監造' in file_name or '(i)' in file_name:
            prefix = 'supervision'
        else:
            prefix = 'construction'  # 預設
        
        # 檢測日報表 vs 週報表 vs 月報表
        if '日報' in file_name or 'write.xlsx' in file_name:
            suffix = 'daily'
        elif '週報' in file_name:
            suffix = 'weekly'
        elif '月報' in file_name:
            suffix = 'monthly'
        else:
            suffix = 'daily'  # 預設
        
        return f"{prefix}_{suffix}"
    
    def update_standard_settings(self, report_type: str, new_settings: Dict[str, Any]):
        """更新標準列印設定"""
        
        if report_type in self.standard_print_settings:
            self.standard_print_settings[report_type].update(new_settings)
            print(f"✅ 已更新 {report_type} 的標準列印設定")
        else:
            print(f"⚠️ 未知的報表類型: {report_type}")
    
    def get_all_original_settings(self) -> Dict[str, Dict]:
        """獲取所有原始檔案的列印設定"""
        
        original_files = {
            'construction_daily': r"excel_report_converter\file_convert\營造日周月報表\日報表\113.02\2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'construction_weekly': r"excel_report_converter\file_convert\營造日周月報表\週報\2022-02-14_2022-02-20(c)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx",
            'construction_monthly': r"excel_report_converter\file_convert\營造日周月報表\月報\2024-01-01~2024-01-31(c)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx",
            'supervision_daily': r"excel_report_converter\file_convert\監造日周月報表\監造日報表\2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
            'supervision_weekly': r"excel_report_converter\file_convert\監造日周月報表\監造週報表\2024-01-29~2024-02-04(i)_海軍馬祖基地指揮部住辦大樓新建工程_週報表.xlsx",
            'supervision_monthly': r"excel_report_converter\file_convert\監造日周月報表\監造月報表\2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_月報表.xlsx"
        }
        
        all_settings = {}
        
        for report_type, file_path in original_files.items():
            settings = self.get_print_settings_from_original(file_path)
            if settings:
                all_settings[report_type] = settings
                
                # 更新標準設定
                if settings.get('scale'):
                    self.standard_print_settings[report_type]['scale'] = settings['scale']
                if settings.get('paperSize'):
                    self.standard_print_settings[report_type]['paperSize'] = settings['paperSize']
        
        return all_settings
    
    def generate_settings_report(self) -> str:
        """生成列印設定報告"""
        
        report_lines = []
        report_lines.append("Excel報表列印設定報告")
        report_lines.append("=" * 50)
        
        # 獲取所有原始設定
        original_settings = self.get_all_original_settings()
        
        for report_type, settings in self.standard_print_settings.items():
            report_lines.append(f"\n{report_type}:")
            report_lines.append(f"  標準設定:")
            report_lines.append(f"    方向: {settings['orientation']}")
            report_lines.append(f"    紙張: {settings['paperSize']}")
            report_lines.append(f"    縮放: {settings['scale']}%")
            report_lines.append(f"    邊距: {settings['margins']}")
            
            if report_type in original_settings:
                orig = original_settings[report_type]
                report_lines.append(f"  原始檔案設定:")
                report_lines.append(f"    方向: {orig.get('orientation', 'N/A')}")
                report_lines.append(f"    紙張: {orig.get('paperSize', 'N/A')}")
                report_lines.append(f"    縮放: {orig.get('scale', 'N/A')}%")
        
        return "\n".join(report_lines)

# 全域實例
print_settings_manager = PrintSettingsManager()

def apply_standard_print_settings(worksheet, report_type: str):
    """便利函數：應用標準列印設定"""
    print_settings_manager.apply_print_settings(worksheet, report_type)

def get_report_type_from_file(file_name: str) -> str:
    """便利函數：從檔案名稱獲取報表類型"""
    return print_settings_manager.detect_report_type(file_name)