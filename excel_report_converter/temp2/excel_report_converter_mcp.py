#!/usr/bin/env python3
"""
Excel Report Converter MCP Server (Fixed)
專為 Excel 報表轉換器系統設計的 MCP 工具
"""

import asyncio
import json
import sqlite3
import hashlib
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

import openpyxl
from openpyxl.styles import Font, Fill, Border
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    LoggingLevel
)

# 添加 src 目錄到 Python 路徑
current_dir = os.path.dirname(os.path.abspath(__file__))
excel_converter_dir = os.path.join(current_dir, 'excel_report_converter')
src_dir = os.path.join(excel_converter_dir, 'src')
sys.path.insert(0, src_dir)

# 導入我們的模組
from database.models import DatabaseManager, ReportData, ReportTemplate, ContractVersion
from template_engine.template_manager import TemplateManager
from template_engine.format_comparator import FormatComparator
from template_engine.dynamic_inserter import DynamicInserter

# 全域配置
DB_PATH = "excel_report_converter/excel_reports.db"
TEMPLATES_DIR = "excel_report_converter/templates"
DATA_DIR = "excel_report_converter/data"


class ExcelReportMCP:
    def __init__(self):
        self.db_path = DB_PATH
        self.templates_dir = Path(TEMPLATES_DIR)
        self.data_dir = Path(DATA_DIR)
        self.init_directories()
        
        # 初始化系統組件
        self.db_manager = DatabaseManager(self.db_path)
        self.template_manager = TemplateManager(self.db_manager, str(self.templates_dir))
        self.format_comparator = FormatComparator(self.db_manager)
        self.dynamic_inserter = DynamicInserter(self.db_manager)
        
        # 初始化資料模型
        self.report_data = ReportData(self.db_manager)
        self.report_template = ReportTemplate(self.db_manager)
        self.contract_version = ContractVersion(self.db_manager)
    
    def init_directories(self):
        """初始化目錄結構"""
        self.templates_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
    
    def identify_report_type(self, filename: str) -> str:
        """識別報表類型"""
        filename_lower = filename.lower()
        if '_write.xlsx' in filename_lower:
            return 'daily'
        elif '週' in filename or 'week' in filename_lower:
            return 'weekly'
        elif '月' in filename or 'month' in filename_lower:
            return 'monthly'
        else:
            return 'unknown'
    
    def calculate_file_hash(self, filepath: str) -> str:
        """計算檔案雜湊值"""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def parse_excel_file(self, filepath: str) -> Dict[str, Any]:
        """解析 Excel 檔案"""
        try:
            workbook = openpyxl.load_workbook(filepath, data_only=False)
            report_type = self.identify_report_type(os.path.basename(filepath))
            file_hash = self.calculate_file_hash(filepath)
            
            sheets_data = []
            for idx, sheet_name in enumerate(workbook.sheetnames):
                sheet = workbook[sheet_name]
                
                # 檢查是否為封面（週報表和月報表的第一個分頁）
                is_cover = (report_type in ['weekly', 'monthly'] and idx == 0)
                
                # 擷取儲存格資料和樣式
                cell_data = {}
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.value is not None:
                            cell_ref = f"{cell.column_letter}{cell.row}"
                            cell_data[cell_ref] = {
                                'value': str(cell.value),
                                'font': {
                                    'name': cell.font.name,
                                    'size': cell.font.size,
                                    'bold': cell.font.bold,
                                    'italic': cell.font.italic,
                                    'color': str(cell.font.color.rgb) if cell.font.color else None
                                },
                                'fill': {
                                    'fgColor': str(cell.fill.fgColor.rgb) if cell.fill.fgColor else None,
                                    'patternType': cell.fill.patternType
                                },
                                'border': {
                                    'top': str(cell.border.top.style) if cell.border.top else None,
                                    'bottom': str(cell.border.bottom.style) if cell.border.bottom else None,
                                    'left': str(cell.border.left.style) if cell.border.left else None,
                                    'right': str(cell.border.right.style) if cell.border.right else None
                                }
                            }
                
                sheets_data.append({
                    'sheet_name': sheet_name,
                    'sheet_index': idx,
                    'cell_data': cell_data,
                    'is_cover': is_cover
                })
            
            return {
                'filename': os.path.basename(filepath),
                'report_type': report_type,
                'file_hash': file_hash,
                'sheets': sheets_data
            }
            
        except Exception as e:
            raise Exception(f"解析 Excel 檔案失敗: {str(e)}")
    
    def register_template(self, template_path: str, report_type: str) -> int:
        """註冊報表範本"""
        try:
            # 使用範本管理器載入和註冊範本
            template_info = self.template_manager.load_template(template_path, report_type)
            template_id = self.template_manager.register_template(template_info)
            return template_id
        except Exception as e:
            raise Exception(f"註冊範本失敗: {str(e)}")
    
    def process_excel_file(self, filepath: str) -> Dict[str, Any]:
        """處理 Excel 檔案並儲存到資料庫"""
        try:
            # 解析檔案
            parsed_data = self.parse_excel_file(filepath)
            report_type = parsed_data['report_type']
            
            # 尋找匹配的範本
            template = self.template_manager.find_matching_template(report_type)
            
            results = []
            for sheet in parsed_data['sheets']:
                if sheet.get('is_cover', False):
                    continue  # 跳過封面
                
                # 如果有範本，進行格式比對和動態調整
                processed_sheet = sheet
                format_matched = True
                inserted_fields = {}
                
                if template:
                    # 格式比對
                    comparison_result = self.format_comparator.compare_with_template(
                        {'sheets': [sheet]}, template
                    )
                    format_matched = comparison_result['format_matched']
                    
                    # 如果格式不匹配，進行動態調整
                    if not format_matched:
                        processed_data = self.dynamic_inserter.process_format_differences(
                            {'sheets': [sheet]}, template, comparison_result['differences']
                        )
                        processed_sheet = processed_data['sheets'][0]
                        inserted_fields = processed_data.get('insertion_metadata', {})
                
                # 擷取關鍵欄位
                fill_date, completion_date, actual_cost = self._extract_key_fields(processed_sheet)
                
                # 計算契約版本和金額
                contract_info = None
                if fill_date:
                    contract_info = self.contract_version.get_by_date(fill_date)
                
                contract_version = contract_info.get('version_name', 'V1') if contract_info else 'V1'
                contract_amount = contract_info.get('amount', 259250000) if contract_info else 259250000
                
                # 儲存到資料庫
                report_data = {
                    'source_file_name': os.path.basename(filepath),
                    'original_file_name': parsed_data['filename'],
                    'report_type': report_type,
                    'sheet_name': sheet['sheet_name'],
                    'sheet_index': sheet['sheet_index'],
                    'fill_date': fill_date,
                    'completion_date': completion_date,
                    'actual_cost': actual_cost,
                    'contract_version': contract_version,
                    'contract_amount': contract_amount,
                    'template_id': template.get('id') if template else None,
                    'format_matched': format_matched,
                    'inserted_fields': inserted_fields,
                    'raw_data': parsed_data,
                    'cell_data': processed_sheet['cell_data'],
                    'is_cover_sheet': sheet.get('is_cover', False),
                    'file_hash': parsed_data['file_hash']
                }
                
                record_id = self.report_data.create(report_data)
                
                results.append({
                    'id': record_id,
                    'sheet_name': sheet['sheet_name'],
                    'report_type': report_type,
                    'format_matched': format_matched,
                    'template_used': template.get('template_name') if template else None
                })
            
            return {
                'success': True,
                'message': f"成功處理檔案: {parsed_data['filename']}",
                'report_type': report_type,
                'sheets_processed': len(results),
                'results': results
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f"處理檔案失敗: {str(e)}"
            }
    
    def query_reports(self, report_type: Optional[str] = None, 
                     start_date: Optional[str] = None, 
                     end_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """查詢報表資料"""
        filters = {}
        if report_type:
            filters['report_type'] = report_type
        if start_date:
            filters['start_date'] = start_date
        if end_date:
            filters['end_date'] = end_date
        
        return self.report_data.query(filters)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """獲取資料庫統計資訊"""
        stats = {}
        
        # 報表資料統計
        all_reports = self.report_data.query()
        stats['total_reports'] = len(all_reports)
        
        # 按類型統計
        type_stats = {}
        for report in all_reports:
            report_type = report.get('report_type', 'unknown')
            type_stats[report_type] = type_stats.get(report_type, 0) + 1
        stats['by_type'] = type_stats
        
        # 範本統計
        templates = self.template_manager.get_all_templates()
        stats['total_templates'] = len(templates)
        
        # 格式匹配統計
        matched_reports = [r for r in all_reports if r.get('format_matched', False)]
        stats['format_matched_reports'] = len(matched_reports)
        stats['format_match_rate'] = len(matched_reports) / len(all_reports) if all_reports else 0
        
        return stats
    
    def _extract_key_fields(self, sheet: Dict[str, Any]) -> tuple:
        """擷取關鍵欄位值"""
        fill_date = None
        completion_date = None
        actual_cost = None
        
        cell_data = sheet.get('cell_data', {})
        
        # 簡化的欄位擷取邏輯
        for cell_ref, cell_info in cell_data.items():
            value = str(cell_info.get('value', '')).strip()
            
            # 這裡需要更複雜的邏輯來識別和擷取實際的資料值
            # 目前只是示例實作
            if '填報日期' in value:
                # 尋找相鄰儲存格的日期值
                pass
            elif '完工日期' in value:
                pass
            elif '實際花費' in value:
                pass
        
        return fill_date, completion_date, actual_cost


# 建立 MCP 伺服器實例
excel_mcp = ExcelReportMCP()
server = Server("excel-report-converter")

@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """列出可用資源"""
    return [
        Resource(
            uri="excel://database/schema",
            name="資料庫結構",
            description="Excel 報表轉換器的資料庫結構",
            mimeType="application/json"
        ),
        Resource(
            uri="excel://templates/list",
            name="範本清單",
            description="已註冊的報表範本清單",
            mimeType="application/json"
        )
    ]

@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """讀取資源內容"""
    if uri == "excel://database/schema":
        return json.dumps({
            "tables": ["report_data", "report_templates", "format_differences", "contract_versions"],
            "description": "Excel 報表轉換器資料庫結構"
        }, ensure_ascii=False, indent=2)
    elif uri == "excel://templates/list":
        templates = excel_mcp.template_manager.get_all_templates()
        return json.dumps(templates, ensure_ascii=False, indent=2)
    else:
        raise ValueError(f"未知資源: {uri}")

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """列出可用工具"""
    return [
        Tool(
            name="process_excel_file",
            description="處理 Excel 報表檔案，自動識別類型並儲存到資料庫",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Excel 檔案的完整路徑"
                    }
                },
                "required": ["filepath"]
            }
        ),
        Tool(
            name="register_template",
            description="註冊報表範本檔案",
            inputSchema={
                "type": "object",
                "properties": {
                    "template_path": {
                        "type": "string",
                        "description": "範本檔案的完整路徑"
                    },
                    "report_type": {
                        "type": "string",
                        "enum": ["daily", "weekly", "monthly"],
                        "description": "報表類型"
                    }
                },
                "required": ["template_path", "report_type"]
            }
        ),
        Tool(
            name="query_reports",
            description="查詢報表資料",
            inputSchema={
                "type": "object",
                "properties": {
                    "report_type": {
                        "type": "string",
                        "enum": ["daily", "weekly", "monthly"],
                        "description": "報表類型（可選）"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "開始日期 (YYYY-MM-DD)（可選）"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "結束日期 (YYYY-MM-DD)（可選）"
                    }
                }
            }
        ),
        Tool(
            name="get_database_stats",
            description="獲取資料庫統計資訊",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_templates",
            description="獲取所有已註冊的範本",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """處理工具調用"""
    try:
        if name == "process_excel_file":
            filepath = arguments.get("filepath")
            if not filepath:
                return [TextContent(type="text", text="錯誤: 未提供檔案路徑")]
            
            result = excel_mcp.process_excel_file(filepath)
            return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        
        elif name == "register_template":
            template_path = arguments.get("template_path")
            report_type = arguments.get("report_type")
            
            if not template_path or not report_type:
                return [TextContent(type="text", text="錯誤: 缺少必要參數")]
            
            template_id = excel_mcp.register_template(template_path, report_type)
            result = {
                "success": True,
                "message": f"成功註冊範本，ID: {template_id}",
                "template_id": template_id
            }
            return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
        
        elif name == "query_reports":
            report_type = arguments.get("report_type")
            start_date = arguments.get("start_date")
            end_date = arguments.get("end_date")
            
            results = excel_mcp.query_reports(report_type, start_date, end_date)
            return [TextContent(type="text", text=json.dumps(results, ensure_ascii=False, indent=2))]
        
        elif name == "get_database_stats":
            stats = excel_mcp.get_database_stats()
            return [TextContent(type="text", text=json.dumps(stats, ensure_ascii=False, indent=2))]
        
        elif name == "get_templates":
            templates = excel_mcp.template_manager.get_all_templates()
            return [TextContent(type="text", text=json.dumps(templates, ensure_ascii=False, indent=2))]
        
        else:
            return [TextContent(type="text", text=f"未知工具: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"工具執行錯誤: {str(e)}")]

async def main():
    """主程式入口"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="excel-report-converter",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(main())