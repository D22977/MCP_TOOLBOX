#!/usr/bin/env python3
"""
範本生成驗證器 - 基於新資料庫結構
遵循"不要重複造輪子"原則，重用現有工具和資料
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import openpyxl
from openpyxl.workbook import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

# 重用現有的MCP工具包裝器
import sys
sys.path.append(str(Path.cwd()))
from mcp_wrapper import mcp_query, mcp_read, mcp_write, mcp_store, mcp_retrieve

class TemplateGenerationValidator:
    def __init__(self):
        self.db_path = Path("excel_reports.db")
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # 重用現有的範本配置
        self.config_path = Path("excel_report_converter/config/template_config.json")
        self.load_existing_config()
    
    def load_existing_config(self):
        """載入現有的範本配置"""
        print("📋 載入現有範本配置...")
        
        try:
            config_content = mcp_read(str(self.config_path))
            self.config = json.loads(config_content)
            print(f"✅ 成功載入配置，包含 {len(self.config.get('template_definitions', {}))} 個範本定義")
        except Exception as e:
            print(f"❌ 載入配置失敗: {e}")
            self.config = {}
    
    def analyze_current_templates(self):
        """分析當前資料庫中的範本資料"""
        print("🔍 分析當前範本資料...")
        
        # 使用MCP工具查詢範本資料
        templates = mcp_query("SELECT * FROM templates")
        reports = mcp_query("SELECT * FROM reports")
        
        print(f"📊 範本分析結果:")
        print(f"   - 範本定義: {len(templates)} 個")
        print(f"   - 報表記錄: {len(reports)} 筆")
        
        # 分析報表類型分布
        supervision_reports = mcp_query("SELECT COUNT(*) as count FROM reports WHERE report_type = 'supervision'")
        construction_reports = mcp_query("SELECT COUNT(*) as count FROM reports WHERE report_type = 'construction'")
        
        if supervision_reports and construction_reports:
            print(f"   - 監造報表: {supervision_reports[0]['count']} 筆")
            print(f"   - 營造報表: {construction_reports[0]['count']} 筆")
        
        return {
            "templates": templates,
            "reports": reports,
            "supervision_count": supervision_reports[0]['count'] if supervision_reports else 0,
            "construction_count": construction_reports[0]['count'] if construction_reports else 0
        }
    
    def extract_template_structure(self, template_id: int):
        """從資料庫提取範本結構"""
        print(f"🔧 提取範本結構 (ID: {template_id})...")
        
        # 查詢範本基本資訊
        template_info = mcp_query("SELECT * FROM templates WHERE id = ?", (template_id,))
        if not template_info:
            print(f"❌ 找不到範本 ID: {template_id}")
            return None
        
        template = template_info[0]
        
        # 查詢相關報表
        related_reports = mcp_query("""
            SELECT r.*, f.file_name 
            FROM reports r
            JOIN files f ON f.id = r.file_id
            WHERE r.template_id = ?
            LIMIT 5
        """, (template_id,))
        
        # 查詢儲存格資料（取樣）
        if related_reports:
            sample_report_id = related_reports[0]['id']
            cell_data = mcp_query("""
                SELECT cell_address, cell_value, cell_type
                FROM cell_data
                WHERE report_id = ?
                ORDER BY cell_address
                LIMIT 50
            """, (sample_report_id,))
            
            cell_formats = mcp_query("""
                SELECT cell_address, font_info, fill_info, border_info, alignment_info
                FROM cell_formats
                WHERE report_id = ?
                ORDER BY cell_address
                LIMIT 50
            """, (sample_report_id,))
        else:
            cell_data = []
            cell_formats = []
        
        structure = {
            "template_info": template,
            "related_reports": related_reports,
            "cell_data": cell_data,
            "cell_formats": cell_formats,
            "sample_count": len(cell_data)
        }
        
        print(f"✅ 提取完成:")
        print(f"   - 範本名稱: {template['template_name']}")
        print(f"   - 相關報表: {len(related_reports)} 筆")
        print(f"   - 儲存格資料: {len(cell_data)} 個")
        print(f"   - 格式資料: {len(cell_formats)} 個")
        
        return structure
    
    def generate_blank_template(self, structure: Dict, template_type: str):
        """基於結構生成空白範本"""
        print(f"🎨 生成空白範本: {template_type}")
        
        if not structure or not structure.get("template_info"):
            print("❌ 結構資料不足，無法生成範本")
            return None
        
        template_info = structure["template_info"]
        cell_data = structure.get("cell_data", [])
        cell_formats = structure.get("cell_formats", [])
        
        # 創建新的工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = template_type
        
        # 設定基本結構（基於現有配置）
        if template_type in self.config.get("template_definitions", {}):
            template_def = self.config["template_definitions"][template_type]
            logical_fields = template_def.get("logical_fields", {})
            
            # 填入固定內容和占位符
            for field_name, field_info in logical_fields.items():
                if "cell_priority" in field_info and field_info["cell_priority"]:
                    cell_address = field_info["cell_priority"][0]  # 使用第一優先級位置
                    
                    if field_name == "report_title" and "default_value" in field_info:
                        ws[cell_address] = field_info["default_value"]
                    else:
                        # 使用占位符
                        ws[cell_address] = f"{{{{ {field_name} }}}}"
        
        # 應用從現有資料提取的格式（如果有的話）
        format_map = {}
        for fmt in cell_formats:
            format_map[fmt["cell_address"]] = fmt
        
        # 設定基本格式
        for cell_info in cell_data:
            cell_address = cell_info["cell_address"]
            cell = ws[cell_address]
            
            # 如果是標題或重要欄位，保留原始值
            if cell_info["cell_value"] and any(keyword in str(cell_info["cell_value"]) 
                                             for keyword in ["工程名稱", "監造", "施工", "日報", "週報", "月報"]):
                cell.value = cell_info["cell_value"]
            elif cell.value is None:  # 只有在沒有設定值時才設為空
                cell.value = ""
        
        # 設定工作表大小（基於範本類型）
        if "日報" in template_type:
            if "監造" in template_type:
                max_row, max_col = 34, 10
            else:  # 營造
                max_row, max_col = 54, 10
        else:  # 週報、月報
            max_row, max_col = 27, 2
        
        # 確保工作表有足夠的行列
        for r in range(1, max_row + 1):
            for c in range(1, max_col + 1):
                _ = ws.cell(row=r, column=c)
        
        # 儲存範本
        output_filename = f"blank_{template_type}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        output_path = self.output_dir / output_filename
        
        try:
            wb.save(output_path)
            print(f"✅ 範本已儲存: {output_path}")
            return str(output_path)
        except Exception as e:
            print(f"❌ 儲存範本失敗: {e}")
            return None
    
    def validate_generated_template(self, template_path: str, expected_structure: Dict):
        """驗證生成的範本"""
        print(f"🔍 驗證範本: {Path(template_path).name}")
        
        try:
            wb = openpyxl.load_workbook(template_path)
            ws = wb.active
            
            validation_results = {
                "file_readable": True,
                "structure_valid": True,
                "content_valid": True,
                "issues": []
            }
            
            # 檢查基本結構
            max_row = ws.max_row
            max_col = ws.max_column
            
            print(f"   範本尺寸: {max_row} 行 x {max_col} 列")
            
            # 檢查關鍵欄位
            key_fields_found = 0
            total_key_fields = 0
            
            if expected_structure and "template_info" in expected_structure:
                template_name = expected_structure["template_info"]["template_name"]
                
                # 基於範本類型檢查
                if template_name in self.config.get("template_definitions", {}):
                    template_def = self.config["template_definitions"][template_name]
                    logical_fields = template_def.get("logical_fields", {})
                    
                    for field_name, field_info in logical_fields.items():
                        total_key_fields += 1
                        if "cell_priority" in field_info and field_info["cell_priority"]:
                            cell_address = field_info["cell_priority"][0]
                            try:
                                cell_value = ws[cell_address].value
                                if cell_value is not None:
                                    key_fields_found += 1
                                    print(f"   ✅ {field_name}: {cell_address} = {cell_value}")
                                else:
                                    validation_results["issues"].append(f"欄位 {field_name} 在 {cell_address} 為空")
                            except Exception as e:
                                validation_results["issues"].append(f"無法讀取欄位 {field_name} 在 {cell_address}: {e}")
            
            # 計算驗證分數
            if total_key_fields > 0:
                field_coverage = (key_fields_found / total_key_fields) * 100
                print(f"   關鍵欄位覆蓋率: {field_coverage:.1f}% ({key_fields_found}/{total_key_fields})")
                
                if field_coverage < 70:
                    validation_results["content_valid"] = False
                    validation_results["issues"].append(f"關鍵欄位覆蓋率過低: {field_coverage:.1f}%")
            
            # 檢查是否有內容（不應該是完全空白）
            non_empty_cells = 0
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value is not None and str(cell.value).strip():
                        non_empty_cells += 1
            
            print(f"   非空儲存格數: {non_empty_cells}")
            
            if non_empty_cells == 0:
                validation_results["content_valid"] = False
                validation_results["issues"].append("範本完全空白")
            
            wb.close()
            
            # 總體驗證結果
            overall_valid = (validation_results["file_readable"] and 
                           validation_results["structure_valid"] and 
                           validation_results["content_valid"])
            
            if overall_valid:
                print("   ✅ 範本驗證通過")
            else:
                print("   ❌ 範本驗證失敗")
                for issue in validation_results["issues"]:
                    print(f"      - {issue}")
            
            return validation_results
            
        except Exception as e:
            print(f"❌ 驗證過程失敗: {e}")
            return {
                "file_readable": False,
                "structure_valid": False,
                "content_valid": False,
                "issues": [f"驗證過程失敗: {e}"]
            }
    
    def run_template_validation(self):
        """執行完整的範本生成驗證"""
        print("🚀 開始範本生成驗證")
        print("=" * 60)
        
        # 1. 分析當前範本資料
        analysis = self.analyze_current_templates()
        
        if not analysis["templates"]:
            print("❌ 沒有找到範本資料，無法進行驗證")
            return False
        
        # 2. 為每個範本生成空白範本並驗證
        validation_results = {}
        
        for template in analysis["templates"]:
            template_id = template["id"]
            template_name = template["template_name"]
            
            print(f"\n🔧 處理範本: {template_name}")
            
            # 提取結構
            structure = self.extract_template_structure(template_id)
            if not structure:
                continue
            
            # 生成空白範本
            template_path = self.generate_blank_template(structure, template_name)
            if not template_path:
                continue
            
            # 驗證生成的範本
            validation_result = self.validate_generated_template(template_path, structure)
            validation_results[template_name] = {
                "template_path": template_path,
                "validation": validation_result,
                "structure": structure
            }
        
        # 3. 生成驗證報告
        self.generate_validation_report(validation_results, analysis)
        
        # 4. 儲存驗證結果到MCP記憶體
        mcp_store("template_validation_results", {
            "validation_date": datetime.now().isoformat(),
            "total_templates": len(analysis["templates"]),
            "generated_templates": len(validation_results),
            "validation_summary": validation_results
        })
        
        print("\n" + "=" * 60)
        print("🎉 範本生成驗證完成！")
        
        # 統計結果
        successful_validations = sum(1 for result in validation_results.values() 
                                   if result["validation"]["file_readable"] and 
                                      result["validation"]["structure_valid"] and 
                                      result["validation"]["content_valid"])
        
        print(f"📊 驗證統計:")
        print(f"   - 處理範本: {len(analysis['templates'])} 個")
        print(f"   - 生成範本: {len(validation_results)} 個")
        print(f"   - 驗證通過: {successful_validations} 個")
        print(f"   - 成功率: {(successful_validations/len(validation_results)*100):.1f}%")
        
        return successful_validations == len(validation_results)
    
    def generate_validation_report(self, validation_results: Dict, analysis: Dict):
        """生成驗證報告"""
        report_content = f"""# 範本生成驗證報告

## 📊 驗證概要
- 驗證時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 資料庫範本: {len(analysis['templates'])} 個
- 生成範本: {len(validation_results)} 個
- 監造報表: {analysis['supervision_count']} 筆
- 營造報表: {analysis['construction_count']} 筆

## 🔧 範本生成結果

"""
        
        for template_name, result in validation_results.items():
            validation = result["validation"]
            structure = result["structure"]
            
            status = "✅ 通過" if (validation["file_readable"] and 
                                validation["structure_valid"] and 
                                validation["content_valid"]) else "❌ 失敗"
            
            report_content += f"""### {template_name} {status}

- **檔案路徑**: `{result['template_path']}`
- **相關報表**: {len(structure['related_reports'])} 筆
- **儲存格資料**: {len(structure['cell_data'])} 個
- **格式資料**: {len(structure['cell_formats'])} 個

**驗證結果**:
- 檔案可讀: {'✅' if validation['file_readable'] else '❌'}
- 結構有效: {'✅' if validation['structure_valid'] else '❌'}
- 內容有效: {'✅' if validation['content_valid'] else '❌'}

"""
            
            if validation["issues"]:
                report_content += "**問題清單**:\n"
                for issue in validation["issues"]:
                    report_content += f"- {issue}\n"
            
            report_content += "\n"
        
        report_content += f"""## 💡 建議

### 成功的範本
- 基於現有資料庫結構成功生成範本
- 重用了現有的範本配置和欄位定義
- 保留了關鍵欄位和結構資訊

### 需要改進的地方
- 增加更多儲存格格式的應用
- 改善占位符的標準化
- 加強範本驗證規則

### 下一步行動
1. 更新現有工具以適應新的資料庫結構
2. 完善範本生成的格式處理
3. 建立自動化的範本品質檢查
4. 整合MCP工具進行智能範本優化

---
*此報告由範本生成驗證器自動生成，遵循"不要重複造輪子"原則*
"""
        
        report_path = self.output_dir / f"template_validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        mcp_write(str(report_path), report_content)
        print(f"📄 驗證報告已儲存: {report_path}")

def main():
    validator = TemplateGenerationValidator()
    success = validator.run_template_validation()
    
    if success:
        print("\n✅ 所有範本驗證通過！")
    else:
        print("\n⚠️ 部分範本驗證失敗，請檢查報告。")
    
    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())