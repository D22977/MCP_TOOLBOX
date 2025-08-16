#!/usr/bin/env python3
"""
Template-Based Converter 資料模型
定義核心資料結構
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

@dataclass
class ContentAnalysis:
    """內容分析結果"""
    fixed_content: Dict[str, Any] = field(default_factory=dict)      # 完全固定的內容
    semi_fixed_content: Dict[str, Any] = field(default_factory=dict)  # 半固定內容（標籤固定，值動態）
    dynamic_content: Dict[str, Any] = field(default_factory=dict)     # 完全動態內容
    optimization_potential: float = 0.0       # 優化潛力百分比
    template_dimensions: Tuple[int, int] = (34, 10)  # 範本尺寸（行，列）
    analysis_timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class CellInfo:
    """儲存格資訊"""
    position: str = ""  # 如 "A1" 或 "A1:B2"
    content: str = ""
    style: str = "default"
    is_merged: bool = False
    data_type: str = "text"  # text, number, date, formula

@dataclass
class PlaceholderInfo:
    """占位符資訊"""
    placeholder: str = ""  # 如 "[PROJECT_NAME]"
    data_source: str = ""  # 資料來源
    data_type: str = "text"
    transformation: str = ""  # 轉換規則
    example_value: str = ""

@dataclass
class StyleInfo:
    """樣式資訊"""
    font_name: str = "Microsoft JhengHei"
    font_size: int = 11
    font_bold: bool = False
    alignment: str = "left"  # left, center, right
    border: bool = False
    background_color: str = ""

@dataclass
class TemplateSpec:
    """範本規格"""
    name: str = ""
    version: str = "1.0.0"
    dimensions: Tuple[int, int] = (34, 10)
    fixed_structure: Dict[str, CellInfo] = field(default_factory=dict)
    placeholder_mappings: Dict[str, PlaceholderInfo] = field(default_factory=dict)
    style_definitions: Dict[str, StyleInfo] = field(default_factory=dict)
    generation_instructions: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class ConstructionData:
    """營造日報資料"""
    project_name: str = ""
    contractor_name: str = ""
    report_date: str = ""
    project_location: str = ""
    construction_content: str = ""
    construction_progress: str = ""
    materials_used: List[str] = field(default_factory=list)
    personnel_count: int = 0
    equipment_used: List[str] = field(default_factory=list)
    quality_checks: List[str] = field(default_factory=list)
    safety_measures: List[str] = field(default_factory=list)
    weather_conditions: str = ""
    issues_found: List[str] = field(default_factory=list)
    raw_data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SupervisionData:
    """監造日報資料"""
    project_name: str = ""
    supervision_unit: str = ""
    report_date: str = ""
    project_location: str = ""
    supervision_content: str = ""
    supervision_progress: str = ""
    quality_control: str = ""
    safety_control: str = ""
    supervisor_name: str = ""
    signature_date: str = ""
    contract_period: str = ""
    start_date: str = ""
    planned_end_date: str = ""
    issues_found: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

@dataclass
class ValidationReport:
    """驗證報告"""
    validation_timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    total_checks: int = 0
    passed_checks: int = 0
    failed_checks: int = 0
    warnings: int = 0
    success_rate: float = 0.0
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

@dataclass
class ConversionResult:
    """轉換結果"""
    success: bool = False
    input_file: str = ""
    output_file: str = ""
    processing_time: float = 0.0
    replacements_made: int = 0
    quality_score: float = 0.0
    template_used: str = ""
    conversion_method: str = "template_based"
    validation_report: Optional[ValidationReport] = None
    error_message: str = ""
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class ConversionConfig:
    """轉換配置"""
    template_path: str = "excel_report_converter/output/fixed_supervision_template.xlsx"  # 使用用戶提供的正確範本
    output_directory: str = "output"
    backup_enabled: bool = True
    validation_enabled: bool = True
    quality_threshold: float = 0.8
    max_processing_time: float = 10.0  # 秒
    placeholder_prefix: str = "["
    placeholder_suffix: str = "]"
    date_format: str = "%Y/%m/%d"
    encoding: str = "utf-8"

# 轉換規則類型
@dataclass
class ConversionRule:
    """轉換規則"""
    rule_id: str = ""
    source_field: str = ""
    target_field: str = ""
    transformation_type: str = "direct"  # direct, mapping, calculation, format
    transformation_params: Dict[str, Any] = field(default_factory=dict)
    validation_rules: List[str] = field(default_factory=list)
    priority: int = 1
    enabled: bool = True

# 錯誤處理類型
class ConversionError(Exception):
    """轉換錯誤"""
    def __init__(self, message: str, error_code: str = "", details: Dict[str, Any] = None):
        super().__init__(message)
        self.error_code = error_code
        self.details = details or {}
        self.timestamp = datetime.now().isoformat()

class TemplateError(ConversionError):
    """範本錯誤"""
    pass

class DataExtractionError(ConversionError):
    """資料提取錯誤"""
    pass

class ValidationError(ConversionError):
    """驗證錯誤"""
    pass