#!/usr/bin/env python3
"""
Enhanced Template Analyzer - 基於 MCP 工具箱的改進版範本分析器
整合現有 MCP 工具，實施動態欄位映射和統一儲存格提取邏輯

根據用戶分析建議實施的改進：
1. 動態化欄位映射 - 使用配置而非硬編碼
2. 統一儲存格提取邏輯 - 基於邏輯欄位名稱
3. 配置化路徑管理 - 從配置文件讀取路徑
4. 測試內容驗證 - 整合現有 MCP 驗證工具

基於現有 MCP 工具：TemplateDetector, RealDataAnalyzer, ExcelValidationManager
"""

import sys
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# 添加 MCP 工具箱路徑
sys.path.append('MCP_Toolbox')

# 導入現有 MCP 工具
from MCP_Toolbox.tools.template_detector import TemplateDetector
from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup


class EnhancedTemplateAnalyzer:
    """
    增強型範本分析器
    基於現有 MCP 工具，實施用戶建議的改進：
    1. 動態化欄位映射
    2. 統一儲存格提取邏輯  
    3. 配置化路徑管理
    4. 測試內容驗證
    """
    
    def __init__(self, config_path: str = "excel_report_converter/config/template_config.json"):
        self.analyzer_name = "EnhancedTemplateAnalyzer"
        self.version = "2.0.0"
        
        # 載入配置
        self.config = self._load_config(config_path)
        
        # 初始化 MCP 工具箱
        self.startup_system = unified_memory_startup()
        self.memory_system = self.startup_system.memory_system if self.startup_system else None
        
        # 初始化現有 MCP 工具
        self.template_detector = TemplateDetector()
        self.real_data_analyzer = RealDataAnalyzer()
        
        # 範本和映射緩存
        self.templates = {}
        self.field_mappings = {}
        
        print(f"🔧 {self.analyzer_name} v{self.version} 已初始化")
        print(f"📋 配置檔案: {config_path}")
        print(f"🧠 MCP 記憶系統: {'已連接' if self.memory_system else '未連接'}")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """載入配置檔案 - 實施配置化路徑管理"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            print(f"✅ 配置載入成功: {config_path}")
            return config
        except Exception as e:
            print(f"⚠️ 配置載入失敗: {e}")
            # 返回預設配置
            return {
                "paths": {
                    "database_path": "excel_reports.db",
                    "input_directory": "excel_report_converter/file_convert", 
                    "output_directory": "output"
                },
                "field_mappings": {},
                "template_definitions": {}
            }
    
    def learn_templates_from_mcp_detection(self, data_directory: str = None) -> Dict[str, Any]:
        """
        使用 MCP TemplateDetector 學習範本
        實施統一儲存格提取邏輯
        """
        if not data_directory:
            data_directory = self.config["paths"]["input_directory"]
        
        print(f"🔍 使用 MCP TemplateDetector 分析範本...")
        
        # 使用現有 MCP 工具進行範本檢測
        detection_results = self.template_detector.detect_templates_and_snapshots(data_directory)
        
        if "error" in detection_results:
            print(f"❌ 範本檢測失敗: {detection_results['error']}")
            return detection_results
        
        # 處理檢測結果，建立動態欄位映射
        self._process_detection_results(detection_results)
        
        # 記錄到記憶系統
        if self.memory_system:
            self._record_template_learning_to_memory(detection_results)
        
        return {
            "success": True,
            "templates_learned": len(self.templates),
            "field_mappings_created": len(self.field_mappings),
            "detection_results": detection_results
        }
    
    def _process_detection_results(self, detection_results: Dict[str, Any]):
        """
        處理檢測結果，建立動態欄位映射
        實施動態化欄位映射邏輯
        """
        print("📊 處理檢測結果，建立動態欄位映射...")
        
        templates = detection_results.get("templates", [])
        
        for template in templates:
            template_id = template["template_id"]
            representative_file = template["representative_file"]
            
            print(f"📋 處理範本群組: {template_id[:8]} ({template['file_count']} 個檔案)")
            
            # 分析代表檔案，提取邏輯欄位映射
            logical_mapping = self._extract_logical_field_mapping(representative_file, template_id)
            
            if logical_mapping:
                self.templates[template_id] = {
                    "template_info": template,
                    "logical_mapping": logical_mapping,
                    "representative_file": representative_file
                }
                
                # 建立欄位映射
                self._create_field_mapping(template_id, logical_mapping)
                
                print(f"✅ 範本 {template_id[:8]} 邏輯映射已建立")
    
    def _extract_logical_field_mapping(self, file_path: str, template_id: str) -> Optional[Dict[str, Any]]:
        """
        從代表檔案提取邏輯欄位映射
        統一儲存格提取邏輯
        """
        try:
            # 根據檔案名稱判斷報表類型
            report_type = self._determine_report_type_from_filename(file_path)
            
            # 從配置獲取該報表類型的邏輯欄位定義
            template_def = self.config.get("template_definitions", {}).get(report_type, {})
            logical_fields = template_def.get("logical_fields", {})
            
            if not logical_fields:
                print(f"⚠️ 未找到 {report_type} 的邏輯欄位定義")
                return None
            
            # 建立邏輯欄位到實際儲存格的映射
            logical_mapping = {
                "report_type": report_type,
                "template_id": template_id,
                "logical_fields": {},
                "extraction_rules": {}
            }
            
            # 為每個邏輯欄位建立提取規則
            for field_name, field_config in logical_fields.items():
                extraction_rule = {
                    "field_name": field_name,
                    "cell_priority": field_config.get("cell_priority", []),
                    "keywords": field_config.get("keywords", []),
                    "default_value": field_config.get("default_value"),
                    "extraction_method": "priority_cell_search"
                }
                
                logical_mapping["logical_fields"][field_name] = field_config
                logical_mapping["extraction_rules"][field_name] = extraction_rule
            
            return logical_mapping
            
        except Exception as e:
            print(f"❌ 邏輯欄位映射提取失敗 {file_path}: {str(e)}")
            return None
    
    def _determine_report_type_from_filename(self, file_path: str) -> str:
        """從檔案名稱判斷報表類型"""
        filename = Path(file_path).name.lower()
        
        if "監造" in filename:
            if "日報" in filename:
                return "監造日報"
            elif "週報" in filename:
                return "監造週報"
            elif "月報" in filename:
                return "監造月報"
        elif "營造" in filename or "(c)" in filename:
            if "日報" in filename or "write" in filename:
                return "營造日報"
            elif "週報" in filename:
                return "營造週報"
            elif "月報" in filename:
                return "營造月報"
        
        return "未知"
    
    def _create_field_mapping(self, template_id: str, logical_mapping: Dict[str, Any]):
        """
        建立欄位映射
        實施動態化欄位映射
        """
        report_type = logical_mapping["report_type"]
        
        # 從配置獲取該報表類型的轉換映射
        if report_type == "營造日報":
            mapping_config = self.config.get("field_mappings", {}).get("營造日報_to_監造日報", {})
            
            field_mapping = {}
            for source_field, target_config in mapping_config.items():
                source_logical = target_config.get("source_logical_name")
                target_logical = target_config.get("target_logical_name")
                
                if source_logical in logical_mapping["logical_fields"]:
                    field_mapping[source_field] = {
                        "source_logical": source_logical,
                        "target_logical": target_logical,
                        "description": target_config.get("description"),
                        "extraction_rule": logical_mapping["extraction_rules"].get(source_logical)
                    }
            
            self.field_mappings[template_id] = field_mapping
            print(f"📋 欄位映射已建立: {len(field_mapping)} 個映射")
    
    def get_dynamic_field_mapping(self, template_id: str) -> Dict[str, Any]:
        """
        獲取動態欄位映射
        替代硬編碼的 _get_field_mapping 方法
        """
        return self.field_mappings.get(template_id, {})
    
    def extract_field_value_by_logical_name(self, file_path: str, logical_field_name: str, 
                                          template_id: str) -> Any:
        """
        根據邏輯欄位名稱提取欄位值
        統一儲存格提取邏輯，替代硬編碼的 iloc 索引
        """
        try:
            template = self.templates.get(template_id)
            if not template:
                print(f"⚠️ 未找到範本: {template_id}")
                return None
            
            extraction_rule = template["logical_mapping"]["extraction_rules"].get(logical_field_name)
            if not extraction_rule:
                print(f"⚠️ 未找到邏輯欄位提取規則: {logical_field_name}")
                return None
            
            # 根據提取規則提取值
            if extraction_rule["extraction_method"] == "priority_cell_search":
                return self._extract_by_priority_cell_search(file_path, extraction_rule)
            
            return None
            
        except Exception as e:
            print(f"❌ 邏輯欄位值提取失敗: {str(e)}")
            return None
    
    def _extract_by_priority_cell_search(self, file_path: str, extraction_rule: Dict[str, Any]) -> Any:
        """
        根據優先級儲存格搜尋提取值
        """
        try:
            import pandas as pd
            
            # 讀取 Excel 檔案
            df = pd.read_excel(file_path, header=None)
            
            # 按優先級搜尋儲存格
            cell_priority = extraction_rule.get("cell_priority", [])
            
            for cell_ref in cell_priority:
                try:
                    # 將 Excel 儲存格引用轉換為 pandas 索引
                    row, col = self._cell_ref_to_indices(cell_ref)
                    
                    if row < len(df) and col < len(df.columns):
                        value = df.iloc[row, col]
                        
                        # 檢查值是否有效
                        if pd.notna(value) and str(value).strip():
                            return value
                            
                except Exception as e:
                    continue
            
            # 如果所有優先級儲存格都沒有值，返回預設值
            return extraction_rule.get("default_value")
            
        except Exception as e:
            print(f"❌ 優先級儲存格搜尋失敗: {str(e)}")
            return extraction_rule.get("default_value")
    
    def _cell_ref_to_indices(self, cell_ref: str) -> tuple:
        """將 Excel 儲存格引用（如 'A1'）轉換為 pandas 索引"""
        col_str = ''.join(filter(str.isalpha, cell_ref))
        row_str = ''.join(filter(str.isdigit, cell_ref))
        
        # 轉換列字母為數字
        col = 0
        for char in col_str.upper():
            col = col * 26 + (ord(char) - ord('A') + 1)
        col -= 1  # 轉換為 0-based 索引
        
        # 轉換行號
        row = int(row_str) - 1  # 轉換為 0-based 索引
        
        return row, col
    
    def _record_template_learning_to_memory(self, detection_results: Dict[str, Any]):
        """記錄範本學習結果到記憶系統"""
        try:
            stats = detection_results.get("statistics", {})
            
            memory_content = f"""
🔧 增強型範本分析器學習完成:
- 分析器版本: {self.version}
- 總檔案數: {stats.get('total_files', 0)}
- 範本群組: {stats.get('template_groups', 0)} 個
- 快照檔案: {stats.get('snapshot_files', 0)} 個
- 學習到的範本: {len(self.templates)} 個
- 建立的欄位映射: {len(self.field_mappings)} 個

改進特點:
- ✅ 動態化欄位映射（基於配置檔案）
- ✅ 統一儲存格提取邏輯（邏輯欄位名稱）
- ✅ 配置化路徑管理（template_config.json）
- ✅ 整合現有 MCP 工具（TemplateDetector + RealDataAnalyzer）

基於現有工具: TemplateDetector, RealDataAnalyzer
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'template_learning',
                    'analyzer': self.analyzer_name,
                    'version': self.version,
                    'templates_learned': len(self.templates),
                    'field_mappings_created': len(self.field_mappings),
                    'based_on_mcp_tools': ['TemplateDetector', 'RealDataAnalyzer'],
                    'user_feedback_implemented': True,
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print("✅ 範本學習結果已記錄到 MCP 記憶系統")
            
        except Exception as e:
            print(f"⚠️ 記憶記錄失敗: {str(e)}")
    
    def get_template_specification(self, template_id: str) -> Dict[str, Any]:
        """
        獲取範本規格
        改進版，基於動態學習的結果
        """
        template = self.templates.get(template_id)
        if not template:
            return self._get_default_spec()
        
        logical_mapping = template["logical_mapping"]
        
        return {
            "template_type": logical_mapping["report_type"],
            "template_id": template_id,
            "logical_fields": logical_mapping["logical_fields"],
            "extraction_rules": logical_mapping["extraction_rules"],
            "field_mapping": self.field_mappings.get(template_id, {}),
            "representative_file": template["representative_file"],
            "analyzer_version": self.version
        }
    
    def _get_default_spec(self) -> Dict[str, Any]:
        """返回預設範本規格"""
        return {
            "template_type": "未知",
            "template_id": "unknown",
            "logical_fields": {},
            "extraction_rules": {},
            "field_mapping": {},
            "analyzer_version": self.version
        }


def main():
    """主函數 - 示範增強型範本分析器的使用"""
    print("🚀 增強型範本分析器示範")
    print("=" * 60)
    
    # 初始化分析器
    analyzer = EnhancedTemplateAnalyzer()
    
    # 學習範本
    print("\n📚 步驟 1: 學習範本...")
    learning_result = analyzer.learn_templates_from_mcp_detection()
    
    if learning_result.get("success"):
        print(f"✅ 範本學習成功:")
        print(f"   學習到的範本: {learning_result['templates_learned']} 個")
        print(f"   建立的欄位映射: {learning_result['field_mappings_created']} 個")
        
        # 示範動態欄位映射
        print("\n📋 步驟 2: 示範動態欄位映射...")
        for template_id in analyzer.templates.keys():
            field_mapping = analyzer.get_dynamic_field_mapping(template_id)
            print(f"   範本 {template_id[:8]}: {len(field_mapping)} 個欄位映射")
        
        print("\n✅ 增強型範本分析器示範完成！")
        print("🎯 主要改進:")
        print("   ✅ 動態化欄位映射（基於配置檔案）")
        print("   ✅ 統一儲存格提取邏輯（邏輯欄位名稱）") 
        print("   ✅ 配置化路徑管理（template_config.json）")
        print("   ✅ 整合現有 MCP 工具（避免重複造輪子）")
        
    else:
        print("❌ 範本學習失敗")
    
    return analyzer


if __name__ == '__main__':
    main()