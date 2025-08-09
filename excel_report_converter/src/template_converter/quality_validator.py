#!/usr/bin/env python3
"""
品質驗證器
驗證轉換結果的正確性和完整性
"""

import os
import pandas as pd
from openpyxl import load_workbook
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from .data_models import (
    ConstructionData, SupervisionData, ValidationReport, 
    ValidationError
)

class QualityValidator:
    """品質驗證器"""
    
    def __init__(self):
        self.validation_rules = self._load_validation_rules()
        print("✅ 品質驗證器已初始化")
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """載入驗證規則"""
        
        return {
            'required_fields': [
                'project_name', 'supervision_unit', 'report_date', 
                'project_location', 'supervision_content'
            ],
            'field_min_lengths': {
                'project_name': 5,
                'supervision_unit': 3,
                'supervision_content': 10
            },
            'date_format_pattern': r'\d{4}/\d{2}/\d{2}',
            'progress_pattern': r'\d+\.?\d*%',
            'max_field_lengths': {
                'project_name': 100,
                'supervision_unit': 50,
                'project_location': 100
            }
        }
    
    def validate_conversion(self, construction_data: ConstructionData, 
                          supervision_data: SupervisionData, 
                          output_file: str) -> ValidationReport:
        """驗證轉換結果"""
        
        print(f"    🔍 執行品質驗證...")
        
        report = ValidationReport()
        
        try:
            # 1. 驗證必填欄位
            self._validate_required_fields(supervision_data, report)
            
            # 2. 驗證資料格式
            self._validate_data_formats(supervision_data, report)
            
            # 3. 驗證資料一致性
            self._validate_data_consistency(construction_data, supervision_data, report)
            
            # 4. 驗證輸出檔案
            self._validate_output_file(output_file, report)
            
            # 5. 驗證轉換邏輯
            self._validate_conversion_logic(construction_data, supervision_data, report)
            
            # 計算成功率
            report.success_rate = report.passed_checks / report.total_checks if report.total_checks > 0 else 0
            
            print(f"      📊 驗證完成: {report.passed_checks}/{report.total_checks} 通過")
            print(f"      📈 成功率: {report.success_rate:.1%}")
            
            if report.issues:
                print(f"      ⚠️ 發現問題: {len(report.issues)} 個")
            
        except Exception as e:
            report.issues.append(f"驗證過程異常: {str(e)}")
            print(f"      ❌ 驗證異常: {e}")
        
        return report
    
    def _validate_required_fields(self, supervision_data: SupervisionData, report: ValidationReport):
        """驗證必填欄位"""
        
        for field_name in self.validation_rules['required_fields']:
            report.total_checks += 1
            
            field_value = getattr(supervision_data, field_name, "")
            
            if not field_value or field_value.strip() == "":
                report.failed_checks += 1
                report.issues.append(f"必填欄位為空: {field_name}")
            elif field_value in ["待填入", "待確認", "未知"]:
                report.warnings += 1
                report.issues.append(f"欄位使用預設值: {field_name} = {field_value}")
            else:
                report.passed_checks += 1
    
    def _validate_data_formats(self, supervision_data: SupervisionData, report: ValidationReport):
        """驗證資料格式"""
        
        import re
        
        # 驗證日期格式
        date_fields = ['report_date', 'signature_date', 'start_date', 'planned_end_date']
        
        for field_name in date_fields:
            report.total_checks += 1
            field_value = getattr(supervision_data, field_name, "")
            
            if field_value and not re.match(self.validation_rules['date_format_pattern'], field_value):
                report.failed_checks += 1
                report.issues.append(f"日期格式錯誤: {field_name} = {field_value}")
            else:
                report.passed_checks += 1
        
        # 驗證進度格式
        if supervision_data.supervision_progress:
            report.total_checks += 1
            if not re.search(self.validation_rules['progress_pattern'], supervision_data.supervision_progress):
                report.warnings += 1
                report.issues.append(f"進度格式可能不正確: {supervision_data.supervision_progress}")
            else:
                report.passed_checks += 1
        
        # 驗證欄位長度
        for field_name, min_length in self.validation_rules['field_min_lengths'].items():
            report.total_checks += 1
            field_value = getattr(supervision_data, field_name, "")
            
            if len(field_value) < min_length:
                report.failed_checks += 1
                report.issues.append(f"欄位長度不足: {field_name} (最少{min_length}字元)")
            else:
                report.passed_checks += 1
        
        # 驗證最大長度
        for field_name, max_length in self.validation_rules['max_field_lengths'].items():
            report.total_checks += 1
            field_value = getattr(supervision_data, field_name, "")
            
            if len(field_value) > max_length:
                report.warnings += 1
                report.issues.append(f"欄位過長: {field_name} (超過{max_length}字元)")
            else:
                report.passed_checks += 1
    
    def _validate_data_consistency(self, construction_data: ConstructionData, 
                                 supervision_data: SupervisionData, report: ValidationReport):
        """驗證資料一致性"""
        
        # 驗證專案名稱一致性
        report.total_checks += 1
        if construction_data.project_name and supervision_data.project_name:
            # 檢查核心關鍵字是否一致
            construction_keywords = set(construction_data.project_name.split())
            supervision_keywords = set(supervision_data.project_name.split())
            
            common_keywords = construction_keywords.intersection(supervision_keywords)
            
            if len(common_keywords) < 2:  # 至少要有2個共同關鍵字
                report.warnings += 1
                report.issues.append("專案名稱可能不一致")
            else:
                report.passed_checks += 1
        else:
            report.failed_checks += 1
            report.issues.append("專案名稱缺失")
        
        # 驗證日期一致性
        report.total_checks += 1
        if construction_data.report_date and supervision_data.report_date:
            if construction_data.report_date != supervision_data.report_date:
                report.warnings += 1
                report.issues.append(f"報表日期不一致: {construction_data.report_date} vs {supervision_data.report_date}")
            else:
                report.passed_checks += 1
        else:
            report.failed_checks += 1
            report.issues.append("報表日期缺失")
        
        # 驗證地點一致性
        report.total_checks += 1
        if construction_data.project_location and supervision_data.project_location:
            if construction_data.project_location not in supervision_data.project_location and \
               supervision_data.project_location not in construction_data.project_location:
                report.warnings += 1
                report.issues.append("工程地點可能不一致")
            else:
                report.passed_checks += 1
        else:
            report.warnings += 1
            report.issues.append("工程地點資訊不完整")
    
    def _validate_output_file(self, output_file: str, report: ValidationReport):
        """驗證輸出檔案"""
        
        # 檢查檔案是否存在
        report.total_checks += 1
        if not os.path.exists(output_file):
            report.failed_checks += 1
            report.issues.append(f"輸出檔案不存在: {output_file}")
            return
        else:
            report.passed_checks += 1
        
        # 檢查檔案大小
        report.total_checks += 1
        file_size = os.path.getsize(output_file)
        if file_size < 1024:  # 小於1KB可能有問題
            report.warnings += 1
            report.issues.append(f"輸出檔案過小: {file_size} bytes")
        else:
            report.passed_checks += 1
        
        # 檢查Excel檔案結構
        try:
            report.total_checks += 1
            workbook = load_workbook(output_file)
            worksheet = workbook.active
            
            # 檢查是否有內容
            has_content = False
            for row in worksheet.iter_rows():
                for cell in row:
                    if cell.value and str(cell.value).strip():
                        has_content = True
                        break
                if has_content:
                    break
            
            if has_content:
                report.passed_checks += 1
            else:
                report.failed_checks += 1
                report.issues.append("輸出檔案沒有內容")
            
            # 檢查是否還有未替換的占位符
            report.total_checks += 1
            placeholder_count = 0
            for row in worksheet.iter_rows():
                for cell in row:
                    if cell.value and isinstance(cell.value, str):
                        if '[' in cell.value and ']' in cell.value:
                            placeholder_count += 1
            
            if placeholder_count > 0:
                report.warnings += 1
                report.issues.append(f"發現 {placeholder_count} 個未替換的占位符")
            else:
                report.passed_checks += 1
                
        except Exception as e:
            report.failed_checks += 1
            report.issues.append(f"無法讀取輸出檔案: {str(e)}")
    
    def _validate_conversion_logic(self, construction_data: ConstructionData, 
                                 supervision_data: SupervisionData, report: ValidationReport):
        """驗證轉換邏輯"""
        
        # 驗證承攬廠商 → 監造單位轉換
        report.total_checks += 1
        if construction_data.contractor_name and supervision_data.supervision_unit:
            # 檢查是否有合理的轉換
            if "監造" in supervision_data.supervision_unit or "顧問" in supervision_data.supervision_unit:
                report.passed_checks += 1
            else:
                report.warnings += 1
                report.issues.append("承攬廠商轉監造單位可能不正確")
        else:
            report.failed_checks += 1
            report.issues.append("承攬廠商或監造單位資訊缺失")
        
        # 驗證施工內容 → 監造內容轉換
        report.total_checks += 1
        if construction_data.construction_content and supervision_data.supervision_content:
            # 檢查是否包含監造相關詞彙
            supervision_keywords = ["監造", "檢查", "檢驗", "管制", "監督"]
            has_supervision_keywords = any(keyword in supervision_data.supervision_content 
                                         for keyword in supervision_keywords)
            
            if has_supervision_keywords:
                report.passed_checks += 1
            else:
                report.warnings += 1
                report.issues.append("監造內容可能缺少監造觀點")
        else:
            report.failed_checks += 1
            report.issues.append("施工內容或監造內容缺失")
        
        # 驗證品質檢查 → 品質管制轉換
        report.total_checks += 1
        if supervision_data.quality_control:
            if "管制" in supervision_data.quality_control or "監督" in supervision_data.quality_control:
                report.passed_checks += 1
            else:
                report.warnings += 1
                report.issues.append("品質管制內容可能需要調整")
        else:
            report.warnings += 1
            report.issues.append("品質管制內容為空")
    
    def generate_validation_summary(self, report: ValidationReport) -> str:
        """生成驗證摘要"""
        
        summary_lines = [
            f"品質驗證報告 - {report.validation_timestamp}",
            "=" * 50,
            f"總檢查項目: {report.total_checks}",
            f"通過檢查: {report.passed_checks}",
            f"失敗檢查: {report.failed_checks}",
            f"警告項目: {report.warnings}",
            f"成功率: {report.success_rate:.1%}",
            ""
        ]
        
        if report.issues:
            summary_lines.append("發現的問題:")
            for i, issue in enumerate(report.issues, 1):
                summary_lines.append(f"  {i}. {issue}")
            summary_lines.append("")
        
        if report.recommendations:
            summary_lines.append("改進建議:")
            for i, rec in enumerate(report.recommendations, 1):
                summary_lines.append(f"  {i}. {rec}")
        
        return "\n".join(summary_lines)
    
    def validate_batch_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """驗證批量轉換結果"""
        
        print("📊 批量結果品質驗證")
        
        batch_stats = {
            'total_files': len(results),
            'successful_conversions': 0,
            'failed_conversions': 0,
            'average_quality_score': 0.0,
            'common_issues': {},
            'quality_distribution': {'high': 0, 'medium': 0, 'low': 0}
        }
        
        total_quality_score = 0.0
        
        for result in results:
            if result.get('success', False):
                batch_stats['successful_conversions'] += 1
                
                quality_score = result.get('quality_score', 0.0)
                total_quality_score += quality_score
                
                # 品質分級
                if quality_score >= 0.8:
                    batch_stats['quality_distribution']['high'] += 1
                elif quality_score >= 0.6:
                    batch_stats['quality_distribution']['medium'] += 1
                else:
                    batch_stats['quality_distribution']['low'] += 1
                
                # 統計常見問題
                validation_report = result.get('validation_report')
                if validation_report and validation_report.issues:
                    for issue in validation_report.issues:
                        issue_key = issue.split(':')[0]  # 取問題類型
                        batch_stats['common_issues'][issue_key] = batch_stats['common_issues'].get(issue_key, 0) + 1
            else:
                batch_stats['failed_conversions'] += 1
        
        # 計算平均品質分數
        if batch_stats['successful_conversions'] > 0:
            batch_stats['average_quality_score'] = total_quality_score / batch_stats['successful_conversions']
        
        print(f"  📊 成功率: {batch_stats['successful_conversions']}/{batch_stats['total_files']}")
        print(f"  📈 平均品質: {batch_stats['average_quality_score']:.1%}")
        
        return batch_stats

def main():
    """主函數 - 測試品質驗證"""
    
    print("🚀 品質驗證器測試")
    print("=" * 40)
    
    validator = QualityValidator()
    
    # 建立測試資料
    construction_data = ConstructionData(
        project_name="海軍馬祖基地指揮部住辦大樓新建工程",
        contractor_name="○○營造公司",
        report_date="2024/02/15",
        project_location="連江縣南竿鄉",
        construction_content="混凝土澆置作業進行中"
    )
    
    supervision_data = SupervisionData(
        project_name="海軍馬祖基地指揮部住辦大樓新建工程",
        supervision_unit="○○工程顧問公司",
        report_date="2024/02/15",
        project_location="連江縣南竿鄉",
        supervision_content="監造檢查: 混凝土澆置作業品質良好"
    )
    
    # 執行驗證
    report = validator.validate_conversion(construction_data, supervision_data, "test_output.xlsx")
    
    # 顯示結果
    print(f"\n📊 驗證結果:")
    print(f"  成功率: {report.success_rate:.1%}")
    print(f"  通過/總計: {report.passed_checks}/{report.total_checks}")
    
    if report.issues:
        print(f"  問題清單:")
        for issue in report.issues[:3]:
            print(f"    • {issue}")

if __name__ == '__main__':
    main()