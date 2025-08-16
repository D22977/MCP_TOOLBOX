#!/usr/bin/env python3
"""
整理output目錄檔案 - 遵循MCP檔案處理原則
保留有用檔案，清理重複和過時檔案
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

class OutputFileOrganizer:
    """Output檔案整理器"""
    
    def __init__(self):
        self.output_dir = Path("excel_report_converter/output")
        
        # 創建正確的MCP資料夾結構
        self.folders = {
            'analysis': self.output_dir / "analysis",      # 核心分析結果
            'reports': self.output_dir / "reports",        # 測試和驗證報告
            'templates': self.output_dir / "templates",    # 範本檔案
            'generated': self.output_dir / "generated",    # 生成的Excel檔案
            'mcp': self.output_dir / "mcp",               # MCP整合報告
            'archive': self.output_dir / "archive"         # 過時檔案歸檔
        }
        
        # 創建所有資料夾
        for folder in self.folders.values():
            folder.mkdir(exist_ok=True)
        
    def organize_files(self):
        """整理output目錄檔案 - 正確的MCP資料夾結構"""
        
        print("🗂️ 整理output目錄檔案 - 遵循MCP檔案處理原則")
        print("📁 創建正確的資料夾結構")
        print("=" * 60)
        
        # 1. 分類並移動檔案到正確資料夾
        self._categorize_and_move_files()
        
        # 2. 識別過時檔案
        outdated_files = self._identify_outdated_files()
        
        # 3. 移動過時檔案到archive
        self._archive_outdated_files(outdated_files)
        
        # 4. 生成檔案清單報告
        self._generate_file_report({})
        
        print(f"\n✅ 檔案整理完成！正確的MCP資料夾結構已建立")
    
    def _categorize_and_move_files(self):
        """分類並移動檔案到正確資料夾"""
        
        file_categories = {
            'analysis': [
                'template_variability_analysis.json',
                'variable_mapping_model.json', 
                'comprehensive_analysis_report.json',
                'template_comparison_analysis.json',
                'construction_nov2022_logic_analysis_*.json'
            ],
            'reports': [
                'template_database_comparison_report_*.json',
                'direct_dynamic_filling_validation_*.json',
                'accuracy_test_report_*.json',
                'conversion_validation_report_*.json',
                'corrected_v3_validation_report_*.json',
                '*_validation_report_*.json'
            ],
            'templates': [
                '監造最佳單一範本.xlsx',
                '監造快照單一範本.xlsx',
                '監造快照單一範本_修正版.xlsx',
                'supervision_blank_template_from_db.xlsx',
                'analyzed_supervision_template.xlsx',
                'cleared_variable_template.xlsx'
            ],
            'generated': [
                '100%準確率_完整29天月報.xlsx',
                '營造轉監造_完整2月報_2024_正確版.xlsx',
                'filled_supervision_report_*.xlsx',
                'test_improved_supervision_report.xlsx',
                '快照轉換測試_*.xlsx'
            ],
            'mcp': [
                'complete_mcp_file_management_report.json',
                'mcp_enhanced_development_report.json',
                'mcp_tools_reality_check.json',
                'mcp_enhanced_conversion_template.json'
            ]
        }
        
        print("📁 分類移動檔案到正確資料夾...")
        
        for category, patterns in file_categories.items():
            target_folder = self.folders[category]
            moved_count = 0
            
            for pattern in patterns:
                if '*' in pattern:
                    # 處理萬用字元
                    import glob
                    matches = glob.glob(str(self.output_dir / pattern))
                    for match_path in matches:
                        match_file = Path(match_path)
                        if match_file.exists() and match_file.parent == self.output_dir:
                            try:
                                shutil.move(str(match_file), str(target_folder / match_file.name))
                                moved_count += 1
                                print(f"  📂 {match_file.name} → {category}/")
                            except Exception as e:
                                print(f"  ❌ 移動失敗 {match_file.name}: {e}")
                else:
                    # 處理確切檔名
                    source_file = self.output_dir / pattern
                    if source_file.exists():
                        try:
                            shutil.move(str(source_file), str(target_folder / pattern))
                            moved_count += 1
                            print(f"  📂 {pattern} → {category}/")
                        except Exception as e:
                            print(f"  ❌ 移動失敗 {pattern}: {e}")
            
            if moved_count > 0:
                print(f"  ✅ {category}/ 資料夾: {moved_count} 個檔案")
    
    def _identify_important_files(self):
        """識別重要檔案"""
        
        important_patterns = {
            # 核心分析結果
            'template_variability_analysis.json': '變動等級分析',
            'variable_mapping_model.json': '變數映射模型', 
            'comprehensive_analysis_report.json': '綜合分析報告',
            
            # 最新測試結果 (保留最新的)
            'template_database_comparison_report_20250813_105759.json': '最新範本比對報告',
            'direct_dynamic_filling_validation_20250813_092558.json': '最新動態填入驗證',
            
            # MCP整合報告
            'complete_mcp_file_management_report.json': 'MCP檔案管理報告',
            'mcp_enhanced_development_report.json': 'MCP增強開發報告',
            'mcp_tools_reality_check.json': 'MCP工具現實檢查',
            
            # 重要範本檔案
            '監造最佳單一範本.xlsx': '用戶正確範本',
            '監造快照單一範本.xlsx': '用戶快照範本',
            'supervision_blank_template_from_db.xlsx': '資料庫空白範本',
            
            # 重要輸出檔案
            '100%準確率_完整29天月報.xlsx': '100%準確率月報',
            '營造轉監造_完整2月報_2024_正確版.xlsx': '營造轉監造完整報告'
        }
        
        existing_important = {}
        for filename, description in important_patterns.items():
            filepath = self.output_dir / filename
            if filepath.exists():
                existing_important[filename] = description
        
        print(f"📋 識別重要檔案: {len(existing_important)} 個")
        for filename, desc in existing_important.items():
            print(f"  ✅ {filename} - {desc}")
        
        return existing_important
    
    def _identify_outdated_files(self):
        """識別過時檔案"""
        
        outdated_patterns = [
            # 重複的測試報告 (保留最新，移動舊版)
            'accuracy_test_report_20250809_140232.json',
            'template_database_comparison_report_20250812_105931.json',
            'template_database_comparison_report_20250812_110012.json',
            
            # 重複的動態填入驗證 (保留最新)
            'dynamic_filling_validation_report_20250813_091414.json',
            'dynamic_filling_validation_report_20250813_092146.json',
            'dynamic_filling_validation_report_20250813_092256.json',
            'dynamic_filling_validation_report_20250813_092506.json',
            
            # 重複的快照收集
            'snapshot_collection_20250813_091414.json',
            'snapshot_collection_20250813_092146.json',
            'snapshot_collection_20250813_092256.json',
            'snapshot_collection_20250813_092506.json',
            
            # 過時的分析報告
            'anomaly_template_strategy_analysis.json',
            'comparison_report_2023-10-01.json',
            
            # 重複的轉換驗證 (保留最新)
            'conversion_validation_report_20250812_090856.json',
            'conversion_validation_report_20250812_091025.json',
            
            # 臨時檔案
            '~$監造最佳單一範本.xlsx'
        ]
        
        existing_outdated = []
        for filename in outdated_patterns:
            filepath = self.output_dir / filename
            if filepath.exists():
                existing_outdated.append(filename)
        
        print(f"\n🗑️ 識別過時檔案: {len(existing_outdated)} 個")
        for filename in existing_outdated:
            print(f"  📦 {filename}")
        
        return existing_outdated
    
    def _archive_outdated_files(self, outdated_files):
        """移動過時檔案到archive目錄"""
        
        if not outdated_files:
            print(f"\n📁 無需歸檔檔案")
            return
        
        print(f"\n📁 歸檔過時檔案到 archive/ 目錄...")
        
        for filename in outdated_files:
            source = self.output_dir / filename
            target = self.folders['archive'] / filename
            
            try:
                shutil.move(str(source), str(target))
                print(f"  📦 {filename} → archive/")
            except Exception as e:
                print(f"  ❌ 移動失敗 {filename}: {e}")
    
    def _generate_file_report(self, important_files):
        """生成檔案清單報告"""
        
        report_content = f"""# Output目錄檔案清單報告

**生成時間**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**整理原則**: 遵循MCP檔案處理原則

## 📋 重要檔案 ({len(important_files)} 個)

### 🎯 核心分析結果
- `template_variability_analysis.json` - 變動等級分析 (45個儲存格分級)
- `variable_mapping_model.json` - 變數映射模型
- `comprehensive_analysis_report.json` - 綜合分析報告

### 🧪 最新測試結果
- `template_database_comparison_report_20250813_105759.json` - 最新範本比對報告
- `direct_dynamic_filling_validation_20250813_092558.json` - 最新動態填入驗證

### 📋 MCP整合報告
- `complete_mcp_file_management_report.json` - MCP檔案管理報告
- `mcp_enhanced_development_report.json` - MCP增強開發報告
- `mcp_tools_reality_check.json` - MCP工具現實檢查

### 📊 重要範本檔案
- `監造最佳單一範本.xlsx` - 用戶正確範本 ⭐
- `監造快照單一範本.xlsx` - 用戶快照範本 ⭐
- `supervision_blank_template_from_db.xlsx` - 資料庫空白範本

### 📈 重要輸出檔案
- `100%準確率_完整29天月報.xlsx` - 100%準確率月報
- `營造轉監造_完整2月報_2024_正確版.xlsx` - 營造轉監造完整報告

## 📁 檔案管理原則

### ✅ 保留標準
- 最新的分析結果
- 核心功能驗證報告
- MCP整合相關檔案
- 用戶提供的正確範本
- 重要的輸出成果

### 📦 歸檔標準
- 重複的測試報告 (保留最新)
- 過時的分析結果
- 臨時檔案和備份檔案
- 開發過程中的中間檔案

## 🎯 建議

1. **定期清理**: 每週檢查並歸檔過時檔案
2. **命名規範**: 使用時間戳記區分版本
3. **重要標記**: 用⭐標記核心檔案
4. **備份策略**: 重要檔案定期備份
"""
        
        report_file = self.output_dir / "FILE_ORGANIZATION_REPORT.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"\n📋 檔案清單報告已生成: {report_file}")

def main():
    """主函數"""
    
    organizer = OutputFileOrganizer()
    organizer.organize_files()

if __name__ == '__main__':
    main()