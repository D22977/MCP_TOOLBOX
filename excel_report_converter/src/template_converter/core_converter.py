#!/usr/bin/env python3
"""
Template-Based Converter 核心轉換器
基於範本的高效營造→監造轉換
"""

import os
import time
import pandas as pd
from openpyxl import load_workbook
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from .data_models import (
    ConversionResult, ConversionConfig, ConstructionData, SupervisionData,
    ValidationReport, ConversionError, TemplateError, DataExtractionError
)
from .data_extractor import DataExtractor
from .template_filler import TemplateFiller
from .quality_validator import QualityValidator

class TemplateBasedConverter:
    """基於範本的轉換器"""
    
    def __init__(self, config: Optional[ConversionConfig] = None):
        self.config = config or ConversionConfig()
        self.data_extractor = DataExtractor()
        self.template_filler = TemplateFiller(self.config)
        self.quality_validator = QualityValidator()
        
        # 確保輸出目錄存在
        os.makedirs(self.config.output_directory, exist_ok=True)
        
        print(f"🔄 Template-Based Converter 已初始化")
        print(f"  📄 範本路徑: {self.config.template_path}")
        print(f"  📁 輸出目錄: {self.config.output_directory}")
    
    def convert_construction_to_supervision(self, construction_file: str, 
                                          output_filename: str = None) -> ConversionResult:
        """主要轉換方法：營造日報 → 監造日報"""
        
        print(f"🚀 開始轉換: {Path(construction_file).name}")
        
        start_time = time.time()
        result = ConversionResult(
            input_file=construction_file,
            template_used=self.config.template_path
        )
        
        try:
            # Step 1: 驗證輸入檔案
            self._validate_input_file(construction_file)
            
            # Step 2: 提取營造資料
            print("  📊 提取營造資料...")
            construction_data = self.data_extractor.extract_construction_data(construction_file)
            
            # Step 3: 轉換為監造資料
            print("  🔄 轉換資料格式...")
            supervision_data = self._transform_data(construction_data)
            
            # Step 4: 載入範本並填充
            print("  📄 載入範本並填充...")
            output_path = self.template_filler.fill_template(
                supervision_data, 
                output_filename or self._generate_output_filename(construction_data)
            )
            
            # Step 5: 品質驗證
            if self.config.validation_enabled:
                print("  ✅ 執行品質驗證...")
                validation_report = self.quality_validator.validate_conversion(
                    construction_data, supervision_data, output_path
                )
                result.validation_report = validation_report
                result.quality_score = validation_report.success_rate
            
            # 完成轉換
            result.success = True
            result.output_file = output_path
            result.processing_time = time.time() - start_time
            result.replacements_made = len(supervision_data.__dict__)
            
            print(f"  ✅ 轉換完成: {Path(output_path).name}")
            print(f"  ⏱️ 處理時間: {result.processing_time:.2f}秒")
            
            if result.quality_score > 0:
                print(f"  📊 品質分數: {result.quality_score:.1%}")
            
        except Exception as e:
            result.success = False
            result.error_message = str(e)
            result.processing_time = time.time() - start_time
            
            print(f"  ❌ 轉換失敗: {e}")
        
        return result
    
    def _validate_input_file(self, file_path: str):
        """驗證輸入檔案"""
        
        if not os.path.exists(file_path):
            raise ConversionError(f"輸入檔案不存在: {file_path}", "FILE_NOT_FOUND")
        
        if not file_path.lower().endswith(('.xlsx', '.xls')):
            raise ConversionError(f"不支援的檔案格式: {file_path}", "UNSUPPORTED_FORMAT")
        
        # 檢查檔案大小（避免過大檔案）
        file_size = os.path.getsize(file_path)
        if file_size > 50 * 1024 * 1024:  # 50MB
            raise ConversionError(f"檔案過大: {file_size/1024/1024:.1f}MB", "FILE_TOO_LARGE")
    
    def _transform_data(self, construction_data: ConstructionData) -> SupervisionData:
        """轉換營造資料為監造資料"""
        
        # 基本資料轉換
        supervision_data = SupervisionData(
            project_name=construction_data.project_name,
            supervision_unit=self._transform_contractor_to_supervision_unit(construction_data.contractor_name),
            report_date=construction_data.report_date,
            project_location=construction_data.project_location,
            supervision_progress=self._transform_progress(construction_data.construction_progress),
            supervisor_name="",  # 需要手動填入
            signature_date=construction_data.report_date
        )
        
        # 內容轉換
        supervision_data.supervision_content = self._transform_construction_content(
            construction_data.construction_content
        )
        
        # 品質管制轉換
        supervision_data.quality_control = self._transform_quality_checks(
            construction_data.quality_checks
        )
        
        # 安全管制轉換
        supervision_data.safety_control = self._transform_safety_measures(
            construction_data.safety_measures
        )
        
        # 問題和建議轉換
        supervision_data.issues_found = construction_data.issues_found
        supervision_data.recommendations = self._generate_recommendations(construction_data)
        
        return supervision_data
    
    def _transform_contractor_to_supervision_unit(self, contractor_name: str) -> str:
        """轉換承攬廠商為監造單位"""
        
        # 簡單的轉換規則
        if "承攬" in contractor_name:
            return contractor_name.replace("承攬廠商", "監造單位")
        elif "營造" in contractor_name:
            return contractor_name.replace("營造", "監造顧問")
        else:
            return f"{contractor_name} 監造單位"
    
    def _transform_progress(self, construction_progress: str) -> str:
        """轉換施工進度為監造進度"""
        
        if not construction_progress:
            return "監造進度待確認"
        
        # 將施工進度轉換為監造進度
        progress_mapping = {
            "施工": "監造",
            "完成": "檢查完成",
            "進行中": "監造中",
            "開始": "監造開始"
        }
        
        result = construction_progress
        for old, new in progress_mapping.items():
            result = result.replace(old, new)
        
        return result
    
    def _transform_construction_content(self, construction_content: str) -> str:
        """轉換施工內容為監造內容"""
        
        if not construction_content:
            return "監造內容待填入"
        
        # 內容轉換規則
        content_mapping = {
            "施工": "監造檢查",
            "澆置": "澆置監督",
            "安裝": "安裝檢查",
            "檢驗": "監造檢驗",
            "測試": "監造測試"
        }
        
        result = construction_content
        for old, new in content_mapping.items():
            result = result.replace(old, new)
        
        # 添加監造觀點
        if result and not result.startswith("監造"):
            result = f"監造檢查: {result}"
        
        return result
    
    def _transform_quality_checks(self, quality_checks: List[str]) -> str:
        """轉換品質檢查為品質管制"""
        
        if not quality_checks:
            return "品質管制項目待確認"
        
        # 轉換為監造觀點的品質管制
        transformed_checks = []
        for check in quality_checks:
            if check:
                transformed_check = check.replace("檢查", "管制").replace("確認", "監督確認")
                transformed_checks.append(f"• {transformed_check}")
        
        return "\n".join(transformed_checks) if transformed_checks else "品質管制正常"
    
    def _transform_safety_measures(self, safety_measures: List[str]) -> str:
        """轉換安全措施為安全管制"""
        
        if not safety_measures:
            return "安全管制項目待確認"
        
        # 轉換為監造觀點的安全管制
        transformed_measures = []
        for measure in safety_measures:
            if measure:
                transformed_measure = measure.replace("執行", "監督執行").replace("檢查", "管制")
                transformed_measures.append(f"• {transformed_measure}")
        
        return "\n".join(transformed_measures) if transformed_measures else "安全管制正常"
    
    def _generate_recommendations(self, construction_data: ConstructionData) -> List[str]:
        """根據營造資料生成監造建議"""
        
        recommendations = []
        
        # 根據發現的問題生成建議
        if construction_data.issues_found:
            recommendations.append("建議加強問題項目的後續追蹤")
        
        # 根據天氣條件生成建議
        if "雨" in construction_data.weather_conditions:
            recommendations.append("建議注意雨天施工安全措施")
        
        # 根據施工內容生成建議
        if "混凝土" in construction_data.construction_content:
            recommendations.append("建議加強混凝土養護期間的監督")
        
        return recommendations
    
    def _generate_output_filename(self, construction_data: ConstructionData) -> str:
        """生成輸出檔案名稱"""
        
        # 基於日期和專案名稱生成檔案名
        date_str = construction_data.report_date.replace("/", "").replace("-", "")
        if not date_str:
            date_str = datetime.now().strftime("%Y%m%d")
        
        project_short = construction_data.project_name[:10] if construction_data.project_name else "監造日報"
        
        return f"{date_str}_監造日報_{project_short}.xlsx"
    
    def batch_convert(self, input_directory: str, file_pattern: str = "*.xlsx") -> List[ConversionResult]:
        """批量轉換"""
        
        print(f"📦 開始批量轉換: {input_directory}")
        
        input_path = Path(input_directory)
        if not input_path.exists():
            raise ConversionError(f"輸入目錄不存在: {input_directory}", "DIRECTORY_NOT_FOUND")
        
        # 尋找符合模式的檔案
        files = list(input_path.glob(file_pattern))
        print(f"  📁 找到 {len(files)} 個檔案")
        
        results = []
        for i, file_path in enumerate(files, 1):
            print(f"\n📄 處理檔案 {i}/{len(files)}: {file_path.name}")
            
            try:
                result = self.convert_construction_to_supervision(str(file_path))
                results.append(result)
                
                if result.success:
                    print(f"  ✅ 成功")
                else:
                    print(f"  ❌ 失敗: {result.error_message}")
                    
            except Exception as e:
                error_result = ConversionResult(
                    input_file=str(file_path),
                    success=False,
                    error_message=str(e)
                )
                results.append(error_result)
                print(f"  ❌ 異常: {e}")
        
        # 統計結果
        successful = sum(1 for r in results if r.success)
        print(f"\n📊 批量轉換完成:")
        print(f"  ✅ 成功: {successful}/{len(results)}")
        print(f"  ❌ 失敗: {len(results) - successful}/{len(results)}")
        
        return results

def main():
    """主函數 - 示範使用"""
    
    print("🚀 Template-Based Converter 示範")
    print("=" * 50)
    
    # 建立轉換器
    converter = TemplateBasedConverter()
    
    # 示範單檔案轉換
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        print(f"\n📄 測試轉換: {Path(test_file).name}")
        result = converter.convert_construction_to_supervision(test_file)
        
        if result.success:
            print(f"✅ 轉換成功!")
            print(f"  輸出檔案: {result.output_file}")
            print(f"  處理時間: {result.processing_time:.2f}秒")
            print(f"  品質分數: {result.quality_score:.1%}")
        else:
            print(f"❌ 轉換失敗: {result.error_message}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")
        print("請提供有效的營造日報檔案進行測試")

if __name__ == '__main__':
    main()