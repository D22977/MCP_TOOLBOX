#!/usr/bin/env python3
"""
讀取監造最佳單一範本
基於fixed_snapshot_template_20250812.xlsx (監造最佳單一範本)
"""

import openpyxl
import json
from pathlib import Path

class SupervisionTemplateReader:
    """監造範本讀取器"""
    
    def __init__(self):
        self.templates_dir = Path("excel_report_converter/templates")
        self.best_template = "fixed_snapshot_template_20250812.xlsx"
        
    def read_supervision_best_template(self):
        """讀取監造最佳單一範本"""
        
        print("📋 讀取監造最佳單一範本...")
        print(f"📄 範本檔案: {self.best_template}")
        
        template_path = self.templates_dir / self.best_template
        
        if not template_path.exists():
            print(f"❌ 範本檔案不存在: {self.best_template}")
            return None
        
        return self._read_complete_template_structure(template_path)
    
    def _read_complete_template_structure(self, template_path):
        """讀取完整範本結構"""
        
        try:
            wb = openpyxl.load_workbook(template_path)
            template_structure = {
                "file_info": {
                    "filename": template_path.name,
                    "sheet_count": len(wb.sheetnames),
                    "sheet_names": wb.sheetnames
                },
                "sheets": {}
            }
            
            print(f"📊 工作表數量: {len(wb.sheetnames)}")
            
            # 讀取所有工作表
            for sheet_name in wb.sheetnames:
                print(f"📄 讀取工作表: {sheet_name}")
                ws = wb[sheet_name]
                
                sheet_data = {
                    "dimensions": {
                        "max_row": ws.max_row,
                        "max_column": ws.max_column
                    },
                    "cells": {},
                    "merged_cells": [],
                    "format_info": {}
                }
                
                # 讀取所有有值的儲存格
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.value is not None:
                            cell_address = cell.coordinate
                            cell_value = str(cell.value).strip() if cell.value else None
                            
                            sheet_data["cells"][cell_address] = {
                                "value": cell_value,
                                "font": {
                                    "name": cell.font.name,
                                    "size": cell.font.size,
                                    "bold": cell.font.bold
                                },
                                "alignment": {
                                    "horizontal": cell.alignment.horizontal,
                                    "vertical": cell.alignment.vertical,
                                    "wrap_text": cell.alignment.wrap_text
                                }
                            }
                
                # 讀取合併儲存格資訊
                for merged_range in ws.merged_cells.ranges:
                    sheet_data["merged_cells"].append(str(merged_range))
                
                template_structure["sheets"][sheet_name] = sheet_data
                print(f"  ✅ {sheet_name}: {len(sheet_data['cells'])} 個儲存格")
            
            wb.close()
            
            print(f"✅ 範本讀取完成!")
            print(f"📊 總工作表: {len(template_structure['sheets'])}")
            
            return template_structure
            
        except Exception as e:
            print(f"❌ 讀取失敗: {e}")
            return None
    
    def save_template_structure(self, template_structure):
        """儲存範本結構到JSON檔案"""
        
        if not template_structure:
            print("❌ 沒有範本結構可儲存")
            return None
        
        print("\n💾 儲存範本結構...")
        
        # 創建輸出目錄
        output_dir = Path("excel_report_converter/analysis_records")
        output_dir.mkdir(exist_ok=True)
        
        # 儲存完整結構
        output_file = output_dir / "supervision_best_template_structure.json"
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(template_structure, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 範本結構已儲存: {output_file}")
            
            # 顯示摘要
            self._display_template_summary(template_structure)
            
            return output_file
            
        except Exception as e:
            print(f"❌ 儲存失敗: {e}")
            return None
    
    def _display_template_summary(self, template_structure):
        """顯示範本摘要"""
        
        print(f"\n📊 監造最佳範本摘要:")
        print(f"📄 檔案: {template_structure['file_info']['filename']}")
        print(f"📋 工作表數量: {template_structure['file_info']['sheet_count']}")
        
        total_cells = 0
        for sheet_name, sheet_data in template_structure["sheets"].items():
            cell_count = len(sheet_data["cells"])
            merged_count = len(sheet_data["merged_cells"])
            total_cells += cell_count
            
            print(f"  📄 {sheet_name}:")
            print(f"    - 儲存格: {cell_count} 個")
            print(f"    - 合併儲存格: {merged_count} 個")
            print(f"    - 範圍: {sheet_data['dimensions']['max_row']}行 × {sheet_data['dimensions']['max_column']}列")
        
        print(f"📈 總儲存格數: {total_cells}")
        
        # 顯示關鍵欄位
        first_sheet_name = list(template_structure["sheets"].keys())[0]
        first_sheet = template_structure["sheets"][first_sheet_name]
        
        key_fields = ['A1', 'A2', 'A3', 'A4', 'A10', 'A11', 'A13', 'A17', 'A22', 'A25']
        
        print(f"\n🔑 關鍵欄位 (第一個工作表):")
        for field in key_fields:
            if field in first_sheet["cells"]:
                value = first_sheet["cells"][field]["value"]
                if value:
                    display_value = value[:50] + "..." if len(value) > 50 else value
                    print(f"  {field}: {display_value}")
                else:
                    print(f"  {field}: (空值)")
            else:
                print(f"  {field}: (不存在)")
    
    def analyze_template_for_format_creation(self, template_structure):
        """分析範本以創建標準格式"""
        
        if not template_structure:
            print("❌ 沒有範本結構可分析")
            return None
        
        print("\n🔍 分析範本以創建標準格式...")
        
        format_analysis = {
            "template_info": template_structure["file_info"],
            "format_patterns": {},
            "standard_fields": {},
            "variable_fields": {},
            "format_requirements": {}
        }
        
        # 分析第一個工作表作為標準
        first_sheet_name = list(template_structure["sheets"].keys())[0]
        first_sheet = template_structure["sheets"][first_sheet_name]
        
        print(f"📄 分析工作表: {first_sheet_name}")
        
        # 分類欄位
        standard_fields = {}  # 固定內容欄位
        variable_fields = {}  # 變動內容欄位
        
        for cell_address, cell_info in first_sheet["cells"].items():
            value = cell_info["value"]
            
            # 判斷是否為標準欄位
            if self._is_standard_field(cell_address, value):
                standard_fields[cell_address] = {
                    "value": value,
                    "type": "standard",
                    "format": cell_info
                }
            else:
                variable_fields[cell_address] = {
                    "value": value,
                    "type": "variable", 
                    "format": cell_info
                }
        
        format_analysis["standard_fields"] = standard_fields
        format_analysis["variable_fields"] = variable_fields
        
        print(f"📊 標準欄位: {len(standard_fields)} 個")
        print(f"📊 變動欄位: {len(variable_fields)} 個")
        
        # 分析格式需求
        format_analysis["format_requirements"] = {
            "total_sheets": len(template_structure["sheets"]),
            "standard_field_count": len(standard_fields),
            "variable_field_count": len(variable_fields),
            "needs_weekly_monthly": True,
            "target_accuracy": "100%"
        }
        
        return format_analysis
    
    def _is_standard_field(self, cell_address, value):
        """判斷是否為標準欄位"""
        
        if not value:
            return False
        
        # 標準欄位通常包含固定文字
        standard_patterns = [
            "公共工程監造報表",
            "表報編號：",
            "本日天氣：", 
            "工程名稱",
            "二、監督依照設計圖說",
            "三、查核材料規格",
            "四、督導工地職業安全",
            "五、其他約定監造事項"
        ]
        
        for pattern in standard_patterns:
            if pattern in value:
                return True
        
        return False

def main():
    """主函數"""
    
    print("📋 讀取監造最佳單一範本")
    print("=" * 50)
    
    reader = SupervisionTemplateReader()
    
    # 1. 讀取監造最佳單一範本
    template_structure = reader.read_supervision_best_template()
    
    if not template_structure:
        print("❌ 無法讀取監造範本")
        return
    
    # 2. 儲存範本結構
    output_file = reader.save_template_structure(template_structure)
    
    # 3. 分析範本以創建標準格式
    format_analysis = reader.analyze_template_for_format_creation(template_structure)
    
    if format_analysis:
        print(f"\n✅ 監造最佳範本分析完成！")
        print(f"📄 範本檔案: {format_analysis['template_info']['filename']}")
        print(f"📊 標準欄位: {format_analysis['format_requirements']['standard_field_count']} 個")
        print(f"📊 變動欄位: {format_analysis['format_requirements']['variable_field_count']} 個")
        print(f"🎯 目標準確率: {format_analysis['format_requirements']['target_accuracy']}")
        
        # 儲存分析結果
        analysis_file = Path("excel_report_converter/analysis_records/supervision_format_analysis.json")
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(format_analysis, f, ensure_ascii=False, indent=2)
        print(f"💾 分析結果已儲存: {analysis_file}")
    
    print(f"\n🎯 下一步: 基於此範本創建6種標準格式範本 (監造/營造 × 日/週/月)")

if __name__ == "__main__":
    main()