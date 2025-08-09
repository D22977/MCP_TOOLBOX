#!/usr/bin/env python3
"""
增強版 MCP Excel 報表轉換系統
整合自適應表格插入和格式匹配功能
"""

import asyncio
import json
from typing import Dict, List, Any, Optional
import os
import sys

from mcp.server import Server
from mcp.types import Tool, TextContent


# 添加 src 目錄到路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.database.database_manager import DatabaseManager
from src.business_logic.output_processor import OutputProcessor
from src.input_layer.enhanced_excel_parser import EnhancedExcelParser
from src.template_engine.adaptive_table_inserter import AdaptiveTableInserter
from src.database.models import SupervisionReport
from src.input_layer.supervision_report_parser import SupervisionReportParser

class EnhancedMCPExcelSystem:
    """增強版 MCP Excel 系統"""
    
    def __init__(self):
        self.server = Server("enhanced-excel-converter")
        self.db_manager = DatabaseManager()
        self.output_processor = OutputProcessor(self.db_manager)
        self.excel_parser = EnhancedExcelParser()
        self.adaptive_inserter = AdaptiveTableInserter(self.db_manager)
        
        # 註冊工具
        self._register_tools()
    
    def _register_tools(self):
        """註冊 MCP 工具"""
        
        @self.server.call_tool()
        async def process_excel_with_adaptation(arguments: dict) -> List[TextContent]:
            """
            處理 Excel 檔案並自動適應格式差異
            
            Args:
                file_path: Excel 檔案路徑
                output_path: 輸出檔案路徑
                template_type: 範本類型 (daily/weekly/monthly)
                force_adaptation: 是否強制適應 (預設: False)
            """
            try:
                file_path = arguments.get("file_path")
                output_path = arguments.get("output_path", "output.xlsx")
                template_type = arguments.get("template_type", "daily")
                force_adaptation = arguments.get("force_adaptation", False)
                
                if not file_path or not os.path.exists(file_path):
                    return [TextContent(type="text", text="錯誤：檔案路徑無效或檔案不存在")]
                
                # 1. 解析 Excel 檔案
                parse_result = await self._parse_excel_file(file_path)
                if not parse_result['success']:
                    return [TextContent(type="text", text=f"解析失敗：{parse_result['error']}")]
                
                report_id = parse_result['report_id']
                
                # 2. 處理資料庫到輸出的完整流程
                output_result = self.output_processor.process_database_to_output(
                    report_id, template_type, output_path
                )
                
                if output_result['success']:
                    result_text = self._format_processing_result(output_result)
                    return [TextContent(type="text", text=result_text)]
                else:
                    return [TextContent(type="text", text=f"處理失敗：{output_result['error']}")]
                    
            except Exception as e:
                return [TextContent(type="text", text=f"系統錯誤：{str(e)}")]
        
        @self.server.call_tool()
        async def analyze_format_differences(arguments: dict) -> List[TextContent]:
            """
            分析檔案格式差異
            
            Args:
                file_path: Excel 檔案路徑
                template_type: 範本類型
            """
            try:
                file_path = arguments.get("file_path")
                template_type = arguments.get("template_type", "daily")
                
                if not file_path or not os.path.exists(file_path):
                    return [TextContent(type="text", text="錯誤：檔案路徑無效")]
                
                # 解析檔案結構
                parse_result = await self._parse_excel_file(file_path)
                if not parse_result['success']:
                    return [TextContent(type="text", text=f"解析失敗：{parse_result['error']}")]
                
                # 獲取原始結構
                original_structure = self.output_processor._get_original_file_structure(parse_result['report_id'])
                
                # 獲取範本結構
                template_path = self.output_processor._select_template(template_type, original_structure)
                template_structure = self.output_processor._load_template_structure(template_path)
                
                # 比較格式
                comparison = self.output_processor.format_comparator.compare_with_template(
                    original_structure, template_structure
                )
                
                result_text = self._format_comparison_result(comparison)
                return [TextContent(type="text", text=result_text)]
                
            except Exception as e:
                return [TextContent(type="text", text=f"分析失敗：{str(e)}")]
        
        @self.server.call_tool()
        async def insert_adaptive_table(arguments: dict) -> List[TextContent]:
            """
            插入自適應表格
            
            Args:
                template_path: 範本檔案路徑
                data: 要插入的資料 (JSON 格式)
                output_path: 輸出檔案路徑
                original_structure: 原始檔案結構 (JSON 格式)
            """
            try:
                template_path = arguments.get("template_path")
                data_json = arguments.get("data", "{}")
                output_path = arguments.get("output_path", "adapted_output.xlsx")
                original_structure_json = arguments.get("original_structure", "{}")
                
                if not template_path or not os.path.exists(template_path):
                    return [TextContent(type="text", text="錯誤：範本檔案路徑無效")]
                
                # 解析 JSON 資料
                try:
                    data = json.loads(data_json)
                    original_structure = json.loads(original_structure_json)
                except json.JSONDecodeError as e:
                    return [TextContent(type="text", text=f"JSON 解析錯誤：{str(e)}")]
                
                # 執行自適應插入
                adapted_path = self.adaptive_inserter.adapt_template_to_data(
                    template_path, data, original_structure
                )
                
                # 如果指定了不同的輸出路徑，複製檔案
                if adapted_path != output_path:
                    import shutil
                    shutil.copy2(adapted_path, output_path)
                    if adapted_path.endswith('_adapted.xlsx'):
                        os.remove(adapted_path)  # 清理臨時檔案
                
                return [TextContent(type="text", text=f"自適應表格插入完成：{output_path}")]
                
            except Exception as e:
                return [TextContent(type="text", text=f"插入失敗：{str(e)}")]
        
        @self.server.call_tool()
        async def get_database_report_data(arguments: dict) -> List[TextContent]:
            """
            從資料庫獲取報表資料
            
            Args:
                report_id: 報表ID
                format: 輸出格式 (json/summary)
            """
            try:
                report_id = arguments.get("report_id")
                output_format = arguments.get("format", "json")
                
                if not report_id:
                    return [TextContent(type="text", text="錯誤：請提供報表ID")]
                
                # 獲取報表資料
                report_data = self.output_processor._get_report_data_from_db(report_id)
                
                if not report_data:
                    return [TextContent(type="text", text="錯誤：找不到指定的報表資料")]
                
                if output_format == "summary":
                    result_text = self._format_report_summary(report_data)
                else:
                    result_text = json.dumps(report_data, ensure_ascii=False, indent=2)
                
                return [TextContent(type="text", text=result_text)]
                
            except Exception as e:
                return [TextContent(type="text", text=f"獲取資料失敗：{str(e)}")]
        
        @self.server.call_tool()
        async def validate_template_compatibility(arguments: dict) -> List[TextContent]:
            """
            驗證範本相容性
            
            Args:
                template_path: 範本檔案路徑
                original_file_path: 原始檔案路徑
            """
            try:
                template_path = arguments.get("template_path")
                original_file_path = arguments.get("original_file_path")
                
                if not template_path or not os.path.exists(template_path):
                    return [TextContent(type="text", text="錯誤：範本檔案路徑無效")]
                
                if not original_file_path or not os.path.exists(original_file_path):
                    return [TextContent(type="text", text="錯誤：原始檔案路徑無效")]
                
                # 解析原始檔案
                parse_result = await self._parse_excel_file(original_file_path)
                if not parse_result['success']:
                    return [TextContent(type="text", text=f"原始檔案解析失敗：{parse_result['error']}")]
                
                # 獲取結構
                original_structure = self.output_processor._get_original_file_structure(parse_result['report_id'])
                template_structure = self.output_processor._load_template_structure(template_path)
                
                # 驗證相容性
                compatibility = self._check_template_compatibility(original_structure, template_structure)
                
                result_text = self._format_compatibility_result(compatibility)
                return [TextContent(type="text", text=result_text)]
                
            except Exception as e:
                return [TextContent(type="text", text=f"驗證失敗：{str(e)}")]

        @self.server.call_tool()
        async def process_supervision_report(arguments: dict) -> List[TextContent]:
            """
            處理監造報表檔案，解析並儲存到資料庫

            Args:
                filepath: 監造報表檔案的路徑
            """
            try:
                filepath = arguments.get("filepath")
                if not filepath or not os.path.exists(filepath):
                    return [TextContent(type="text", text="錯誤：檔案路徑無效或檔案不存在")]

                parser = SupervisionReportParser()
                parse_result = parser.parse(filepath)

                if not parse_result['success']:
                    return [TextContent(type="text", text=f"解析監造報表失敗：{parse_result['error']}")]

                report_model = SupervisionReport(self.db_manager)
                report_id = report_model.create(parse_result['data'])

                return [TextContent(type="text", text=json.dumps({'success': True, 'report_id': report_id}))]

            except Exception as e:
                return [TextContent(type="text", text=f"處理監造報表時發生系統錯誤：{str(e)}")]

        @self.server.call_tool()
        async def compare_reports_by_date(arguments: dict) -> List[TextContent]:
            """
            根據日期比較營造報表和監造報表的差異

            Args:
                report_date: 要比較的日期 (YYYY-MM-DD)
            """
            try:
                report_date = arguments.get("report_date")
                if not report_date:
                    return [TextContent(type="text", text="錯誤：未提供報表日期")]

                # 查詢營造報表
                construction_report_model = ReportData(self.db_manager)
                construction_reports = construction_report_model.query({'report_date': report_date})

                # 查詢監造報表
                supervision_report_model = SupervisionReport(self.db_manager)
                supervision_report = supervision_report_model.get_by_date(report_date)

                if not construction_reports or not supervision_report:
                    return [TextContent(type="text", text=f"找不到日期為 {report_date} 的完整報表對")]

                # 進行比較 (簡化邏輯)
                # 假設我們只比較第一份營造報表
                construction_report = construction_reports[0]
                discrepancies = []

                # 比較進度
                # 注意：欄位名稱和類型可能不同，需要健壯的比較
                # construction_progress = ... # 需要從 construction_report 的 cell_data 中提取
                # supervision_progress = supervision_report.get('project_progress', 0.0)
                # if construction_progress != supervision_progress:
                #     discrepancies.append({
                #         'field': 'project_progress',
                #         'construction_value': construction_progress,
                #         'supervision_value': supervision_progress
                #     })

                # 這裡應有更詳細的比較邏輯
                # 暫時返回一個表示找到資料的訊息
                comparison_result = {
                    'report_date': report_date,
                    'construction_report_id': construction_report['id'],
                    'supervision_report_id': supervision_report['id'],
                    'discrepancies': discrepancies, # 差異列表
                    'message': 'Comparison logic not fully implemented yet.'
                }

                return [TextContent(type="text", text=json.dumps(comparison_result, ensure_ascii=False, indent=2))]

            except Exception as e:
                return [TextContent(type="text", text=f"比較報表時發生系統錯誤：{str(e)}")]

        @self.server.call_tool()
        async def learn_from_comparison(arguments: dict) -> List[TextContent]:
            """
            比對兩個報表檔案，學習格式差異，並將學習結果儲存為一個新的「異常處理規則」。

            Args:
                source_construction_report_path: 來源營造報表的路徑
                target_supervision_report_path: 目標監造報表的路徑
            """
            try:
                source_path = arguments.get("source_construction_report_path")
                target_path = arguments.get("target_supervision_report_path")

                if not source_path or not os.path.exists(source_path):
                    return [TextContent(type="text", text="錯誤：來源營造報表路徑無效")]
                if not target_path or not os.path.exists(target_path):
                    return [TextContent(type="text", text="錯誤：目標監造報表路徑無效")]

                # 1. 解析兩個檔案
                construction_parser = EnhancedExcelParser()
                supervision_parser = SupervisionReportParser()

                construction_result = construction_parser.parse_excel_file(source_path)
                supervision_result = supervision_parser.parse(target_path)

                if not construction_result['success'] or not supervision_result['success']:
                    return [TextContent(type="text", text="錯誤：解析報表時發生錯誤")]

                # 2. 比較並學習規則 (簡化邏輯)
                # 這裡應該有複雜的比較邏輯來生成規則
                # 暫時，我們只記錄一個簡單的日誌
                rule = {
                    'source_hash': construction_result.get('file_hash', ''),
                    'target_hash': supervision_result.get('file_hash', ''),
                    'learned_at': datetime.now().isoformat(),
                    'rule_details': 'Learned new mapping for supervision report.' # 應為詳細規則
                }

                # 3. 儲存規則 (需要新的資料庫模型)
                # self.db_manager.save_anomaly_rule(rule)

                return [TextContent(type="text", text=json.dumps({'success': True, 'learned_rule': rule}))]

            except Exception as e:
                return [TextContent(type="text", text=f"學習時發生系統錯誤：{str(e)}")]
        
        # 註冊工具定義
        self.server.list_tools = lambda: [
            Tool(
                name="process_excel_with_adaptation",
                description="處理 Excel 檔案並自動適應格式差異，支援表格插入和範本調整",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Excel 檔案路徑"},
                        "output_path": {"type": "string", "description": "輸出檔案路徑"},
                        "template_type": {"type": "string", "enum": ["daily", "weekly", "monthly"], "description": "範本類型"},
                        "force_adaptation": {"type": "boolean", "description": "是否強制適應格式"}
                    },
                    "required": ["file_path"]
                }
            ),
            Tool(
                name="analyze_format_differences",
                description="分析檔案與範本的格式差異，識別需要調整的部分",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Excel 檔案路徑"},
                        "template_type": {"type": "string", "enum": ["daily", "weekly", "monthly"], "description": "範本類型"}
                    },
                    "required": ["file_path"]
                }
            ),
            Tool(
                name="insert_adaptive_table",
                description="在範本中插入自適應表格，根據原始檔案結構調整格式",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "template_path": {"type": "string", "description": "範本檔案路徑"},
                        "data": {"type": "string", "description": "要插入的資料 (JSON 格式)"},
                        "output_path": {"type": "string", "description": "輸出檔案路徑"},
                        "original_structure": {"type": "string", "description": "原始檔案結構 (JSON 格式)"}
                    },
                    "required": ["template_path", "data"]
                }
            ),
            Tool(
                name="get_database_report_data",
                description="從資料庫獲取報表資料，支援不同的輸出格式",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "report_id": {"type": "string", "description": "報表ID"},
                        "format": {"type": "string", "enum": ["json", "summary"], "description": "輸出格式"}
                    },
                    "required": ["report_id"]
                }
            ),
            Tool(
                name="validate_template_compatibility",
                description="驗證範本與原始檔案的相容性",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "template_path": {"type": "string", "description": "範本檔案路徑"},
                        "original_file_path": {"type": "string", "description": "原始檔案路徑"}
                    },
                    "required": ["template_path", "original_file_path"]
                }
            ),
            Tool(
                name="process_supervision_report",
                description="處理監造報表檔案，解析並儲存到資料庫",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "filepath": {"type": "string", "description": "監造報表檔案的路徑"}
                    },
                    "required": ["filepath"]
                }
            ),
            Tool(
                name="compare_reports_by_date",
                description="根據日期比較營造報表和監造報表的差異",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "report_date": {"type": "string", "description": "要比較的日期 (YYYY-MM-DD)"}
                    },
                    "required": ["report_date"]
                }
            ),
            Tool(
                name="learn_from_comparison",
                description="比對兩個報表檔案，學習格式差異，並將學習結果儲存為一個新的「異常處理規則」。",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "source_construction_report_path": {"type": "string", "description": "來源營造報表的路徑"},
                        "target_supervision_report_path": {"type": "string", "description": "目標監造報表的路徑"}
                    },
                    "required": ["source_construction_report_path", "target_supervision_report_path"]
                }
            )
        ]
    
    async def _parse_excel_file(self, file_path: str) -> Dict[str, Any]:
        """解析 Excel 檔案"""
        try:
            result = self.excel_parser.parse_excel_file(file_path)
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _format_processing_result(self, result: Dict[str, Any]) -> str:
        """格式化處理結果"""
        if result['success']:
            text = f"✅ Excel 報表處理完成\n\n"
            text += f"📁 輸出檔案: {result['output_file']}\n"
            text += f"🔄 格式匹配: {'是' if result['format_matched'] else '否'}\n"
            text += f"⚙️ 應用適應: {'是' if result['adaptations_applied'] else '否'}\n\n"
            
            summary = result.get('processing_summary', {})
            if summary:
                text += "📊 處理摘要:\n"
                text += f"  • 總差異數: {summary.get('total_differences', 0)}\n"
                text += f"  • 缺失欄位: {summary.get('missing_fields', 0)}\n"
                text += f"  • 額外欄位: {summary.get('extra_fields', 0)}\n"
            
            return text
        else:
            return f"❌ 處理失敗: {result.get('error', '未知錯誤')}"
    
    def _format_comparison_result(self, comparison: Dict[str, Any]) -> str:
        """格式化比較結果"""
        text = f"📋 格式差異分析結果\n\n"
        text += f"🔍 格式匹配: {'是' if comparison['format_matched'] else '否'}\n\n"
        
        if comparison.get('missing_fields'):
            text += f"❌ 缺失欄位 ({len(comparison['missing_fields'])}):\n"
            for field in comparison['missing_fields'][:5]:  # 只顯示前5個
                text += f"  • {field.get('name', 'unknown')}\n"
            if len(comparison['missing_fields']) > 5:
                text += f"  ... 還有 {len(comparison['missing_fields']) - 5} 個\n"
            text += "\n"
        
        if comparison.get('extra_fields'):
            text += f"➕ 額外欄位 ({len(comparison['extra_fields'])}):\n"
            for field in comparison['extra_fields'][:5]:
                text += f"  • {field.get('name', 'unknown')}\n"
            if len(comparison['extra_fields']) > 5:
                text += f"  ... 還有 {len(comparison['extra_fields']) - 5} 個\n"
            text += "\n"
        
        summary = comparison.get('summary', {})
        if summary:
            text += f"📊 差異統計:\n"
            text += f"  • 總差異數: {summary.get('total_differences', 0)}\n"
            text += f"  • 關鍵差異: {summary.get('critical_differences', 0)}\n"
            text += f"  • 輕微差異: {summary.get('minor_differences', 0)}\n"
        
        return text
    
    def _format_report_summary(self, report_data: Dict[str, Any]) -> str:
        """格式化報表摘要"""
        header = report_data.get('header', {})
        records = report_data.get('records', [])
        summary = report_data.get('summary', {})
        
        text = f"📊 報表資料摘要\n\n"
        text += f"🆔 報表ID: {header.get('report_id', 'N/A')}\n"
        text += f"📝 報表類型: {header.get('report_type', 'N/A')}\n"
        text += f"🏗️ 工程名稱: {header.get('project_name', 'N/A')}\n"
        text += f"📅 報表日期: {header.get('report_date', 'N/A')}\n"
        text += f"👤 填報人員: {header.get('reporter', 'N/A')}\n\n"
        
        text += f"📋 記錄數量: {len(records)}\n\n"
        
        if summary:
            text += f"📈 統計摘要:\n"
            for key, value in summary.items():
                text += f"  • {key}: {value}\n"
        
        return text
    
    def _check_template_compatibility(self, original: Dict[str, Any], 
                                    template: Dict[str, Any]) -> Dict[str, Any]:
        """檢查範本相容性"""
        compatibility = {
            'compatible': True,
            'compatibility_score': 0.0,
            'issues': [],
            'recommendations': []
        }
        
        # 簡化的相容性檢查
        original_columns = self.adaptive_inserter._extract_columns_info(original)
        template_columns = self.adaptive_inserter._extract_columns_info(template)
        
        matched_columns = 0
        for orig_col in original_columns:
            if self.adaptive_inserter._find_matching_column(orig_col, template_columns):
                matched_columns += 1
            else:
                compatibility['issues'].append(f"原始檔案欄位 '{orig_col['name']}' 在範本中找不到對應")
        
        if original_columns:
            compatibility['compatibility_score'] = matched_columns / len(original_columns)
        
        if compatibility['compatibility_score'] < 0.8:
            compatibility['compatible'] = False
            compatibility['recommendations'].append("建議使用自適應模式處理格式差異")
        
        return compatibility
    
    def _format_compatibility_result(self, compatibility: Dict[str, Any]) -> str:
        """格式化相容性結果"""
        text = f"🔍 範本相容性驗證結果\n\n"
        text += f"✅ 相容性: {'是' if compatibility['compatible'] else '否'}\n"
        text += f"📊 相容性分數: {compatibility['compatibility_score']:.2%}\n\n"
        
        if compatibility.get('issues'):
            text += f"⚠️ 發現問題 ({len(compatibility['issues'])}):\n"
            for issue in compatibility['issues'][:3]:
                text += f"  • {issue}\n"
            if len(compatibility['issues']) > 3:
                text += f"  ... 還有 {len(compatibility['issues']) - 3} 個問題\n"
            text += "\n"
        
        if compatibility.get('recommendations'):
            text += f"💡 建議:\n"
            for rec in compatibility['recommendations']:
                text += f"  • {rec}\n"
        
        return text

async def main():
    """主函數"""
    system = EnhancedMCPExcelSystem()
    
    # 啟動 MCP 伺服器
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await system.server.run(
            read_stream,
            write_stream,
            system.server.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())