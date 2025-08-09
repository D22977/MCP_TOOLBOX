#!/usr/bin/env python3
"""
Excel Report Converter MCP Server
專為 Excel 報表轉換器系統設計的 MCP 工具
"""

import asyncio
import json
import sqlite3
import hashlib
import os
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

# 全域配置
DB_PATH = "excel_reports.db"
TEMPLATES_DIR = "templates"
DATA_DIR = "data"

class ExcelReportMCP:
    def __init__(self):
        self.db_path = DB_PATH
        self.templates_dir = Path(TEMPLATES_DIR)
        self.data_dir = Path(DATA_DIR)
        self.init_directories()
        self.init_database()
    
    def init_directories(self):
        """初始化目錄結構"""
        self.templates_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
    
    def init_database(self):
        """初始化資料庫結構"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 報表資料表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS report_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file_name TEXT NOT NULL,
                    original_file_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    sheet_name TEXT NOT NULL,
                    sheet_index INTEGER NOT NULL,
                    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    report_date DATE,
                    fill_date DATE,
                    completion_date DATE,
                    actual_cost DECIMAL(15,2),
                    contract_version TEXT,
                    contract_amount DECIMAL(15,2),
                    template_id INTEGER,
                    format_matched BOOLEAN DEFAULT FALSE,
                    inserted_fields TEXT,
                    raw_data TEXT,
                    cell_data TEXT,
                    is_cover_sheet BOOLEAN DEFAULT FALSE,
                    file_hash TEXT
                )
            """)
            
            # 範本管理表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS report_templates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    template_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    template_path TEXT NOT NULL,
                    template_hash TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE,
                    template_structure TEXT,
                    field_positions TEXT,
                    style_template TEXT
                )
            """)
            
            # 格式差異記錄表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS format_differences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_file_id INTEGER,
                    template_id INTEGER,
                    difference_type TEXT,
                    field_name TEXT,
                    expected_position TEXT,
                    actual_position TEXT,
                    action_taken TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (source_file_id) REFERENCES report_data(id),
                    FOREIGN KEY (template_id) REFERENCES report_templates(id)
                )
            """)
            
            # 契約版本表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS contract_versions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version_name TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE,
                    amount DECIMAL(15,2) NOT NULL,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 插入預設契約版本
            cursor.execute("SELECT COUNT(*) FROM contract_versions")
            if cursor.fetchone()[0] == 0:
                cursor.executemany("""
                    INSERT INTO contract_versions (version_name, start_date, end_date, amount, description)
                    VALUES (?, ?, ?, ?, ?)
                """, [
                    ('V1', '1900-01-01', '2024-03-26', 259250000, '第一版契約'),
                    ('V2', '2024-03-27', '2025-05-19', 259055906, '第二版契約'),
                    ('V3', '2025-05-20', '2099-12-31', 259250000, '第三版契約')
                ])
            
            conn.commit()
    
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
    
    def get_contract_version(self, fill_date: str) -> tuple:
        """根據填報日期獲取契約版本和金額"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT version_name, amount FROM contract_versions
                WHERE ? BETWEEN start_date AND end_date
            """, (fill_date,))
            result = cursor.fetchone()
            return result if result else ('Unknown', 0)
    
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
                
                if is_cover:
                    continue  # 跳過封面
                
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
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"範本檔案不存在: {template_path}")
        
        template_data = self.parse_excel_file(template_path)
        template_hash = self.calculate_file_hash(template_path)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO report_templates 
                (template_name, report_type, template_path, template_hash, 
                 template_structure, field_positions, style_template)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                os.path.basename(template_path),
                report_type,
                template_path,
                template_hash,
                json.dumps(template_data),
                json.dumps({}),  # 待實作欄位位置解析
                json.dumps({})   # 待實作樣式範本
            ))
            return cursor.lastrowid
    
    def process_excel_file(self, filepath: str) -> Dict[str, Any]:
        """處理 Excel 檔案並儲存到資料庫"""
        try:
            # 解析檔案
            parsed_data = self.parse_excel_file(filepath)
            
            # 儲存到資料庫
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                results = []
                for sheet in parsed_data['sheets']:
                    # 擷取關鍵欄位（簡化版本，實際需要更複雜的邏輯）
                    fill_date = None
                    completion_date = None
                    actual_cost = None
                    
                    # 尋找填報日期、完工日期、實際花費
                    for cell_ref, cell_info in sheet['cell_data'].items():
                        value = cell_info['value'].lower()
                        if '填報日期' in value or '填報' in value:
                            # 尋找相鄰儲存格的日期值
                            pass
                        elif '完工日期' in value or '完工' in value:
                            pass
                        elif '實際花費' in value or '花費' in value:
                            pass
                    
                    # 計算契約版本和金額
                    contract_version, contract_amount = ('V1', 259250000)  # 預設值
                    if fill_date:
                        contract_version, contract_amount = self.get_contract_version(fill_date)
                    
                    # 插入資料
                    cursor.execute("""
                        INSERT INTO report_data 
                        (source_file_name, original_file_name, report_type, sheet_name, 
                         sheet_index, fill_date, completion_date, actual_cost, 
                         contract_version, contract_amount, raw_data, cell_data, 
                         is_cover_sheet, file_hash)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        os.path.basename(filepath),
                        parsed_data['filename'],
                        parsed_data['report_type'],
                        sheet['sheet_name'],
                        sheet['sheet_index'],
                        fill_date,
                        completion_date,
                        actual_cost,
                        contract_version,
                        contract_amount,
                        json.dumps(parsed_data),
                        json.dumps(sheet['cell_data']),
                        sheet['is_cover'],
                        parsed_data['file_hash']
                    ))
                    
                    results.append({
                        'id': cursor.lastrowid,
                        'sheet_name': sheet['sheet_name'],
                        'report_type': parsed_data['report_type']
                    })
                
                conn.commit()
                
            return {
                'success': True,
                'message': f"成功處理檔案: {parsed_data['filename']}",
                'report_type': parsed_data['report_type'],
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
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM report_data WHERE 1=1"
            params = []
            
            if report_type:
                query += " AND report_type = ?"
                params.append(report_type)
            
            if start_date:
                query += " AND fill_date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND fill_date <= ?"
                params.append(end_date)
            
            query += " ORDER BY imported_at DESC"
            
            cursor.execute(query, params)
            columns = [description[0] for description in cursor.description]
            
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
            
            return results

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
        with sqlite3.connect(excel_mcp.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM report_templates WHERE is_active = 1")
            templates = cursor.fetchall()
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
            with sqlite3.connect(excel_mcp.db_path) as conn:
                cursor = conn.cursor()
                
                stats = {}
                tables = ["report_data", "report_templates", "format_differences", "contract_versions"]
                
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    stats[table] = cursor.fetchone()[0]
                
                return [TextContent(type="text", text=json.dumps(stats, ensure_ascii=False, indent=2))]
        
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