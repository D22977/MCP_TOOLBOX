# -*- coding: utf-8 -*-
"""
資料庫管理器 MCP 版本
符合 MCP 原則：100% MCP 工具驅動，0% Python 標準庫
"""

from typing import Dict, List, Any, Optional
from mcp_tool_registry import MCPToolRegistry

class DatabaseManagerMCP:
    """符合 MCP 原則的資料庫管理器"""
    
    def __init__(self):
        """初始化資料庫管理器"""
        self.registry = MCPToolRegistry()
        self._log_info("DatabaseManagerMCP 初始化完成")
    
    def _log_info(self, message: str) -> None:
        """記錄資訊日誌"""
        self.registry.call_tool("logging", {
            "level": "info",
            "message": message,
            "component": "DatabaseManagerMCP"
        })
    
    def _log_error(self, message: str) -> None:
        """記錄錯誤日誌"""
        self.registry.call_tool("logging", {
            "level": "error",
            "message": message,
            "component": "DatabaseManagerMCP"
        })
    
    def get_daily_records(self, date: str) -> List[Dict[str, Any]]:
        """獲取日報記錄"""
        try:
            self._log_info(f"獲取日報記錄: {date}")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "select",
                "table": "daily_reports",
                "conditions": {"date": date},
                "fields": ["id", "date", "department", "sales", "profit", "expenses"]
            })
            
            if result.get("success"):
                records = result.get("data", [])
                self._log_info(f"成功獲取 {len(records)} 條日報記錄")
                return records
            else:
                self._log_error(f"獲取日報記錄失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"獲取日報記錄異常: {str(e)}")
            return []
    
    def get_weekly_records(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """獲取週報記錄"""
        try:
            self._log_info(f"獲取週報記錄: {start_date} 到 {end_date}")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "select",
                "table": "weekly_reports",
                "conditions": {
                    "start_date": start_date,
                    "end_date": end_date
                },
                "fields": ["id", "week", "department", "total_sales", "total_profit", "avg_performance"]
            })
            
            if result.get("success"):
                records = result.get("data", [])
                self._log_info(f"成功獲取 {len(records)} 條週報記錄")
                return records
            else:
                self._log_error(f"獲取週報記錄失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"獲取週報記錄異常: {str(e)}")
            return []
    
    def get_monthly_records(self, year: int, month: int) -> List[Dict[str, Any]]:
        """獲取月報記錄"""
        try:
            self._log_info(f"獲取月報記錄: {year}年{month}月")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "select",
                "table": "monthly_reports",
                "conditions": {
                    "year": year,
                    "month": month
                },
                "fields": ["id", "month", "department", "monthly_sales", "monthly_profit", "growth_rate"]
            })
            
            if result.get("success"):
                records = result.get("data", [])
                self._log_info(f"成功獲取 {len(records)} 條月報記錄")
                return records
            else:
                self._log_error(f"獲取月報記錄失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"獲取月報記錄異常: {str(e)}")
            return []
    
    def get_report_metadata(self, report_type: str) -> Dict[str, Any]:
        """獲取報表元數據"""
        try:
            self._log_info(f"獲取報表元數據: {report_type}")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "select",
                "table": "report_metadata",
                "conditions": {"report_type": report_type},
                "fields": ["template_path", "output_format", "required_fields", "validation_rules"]
            })
            
            if result.get("success"):
                metadata = result.get("data", [])
                if metadata:
                    self._log_info(f"成功獲取 {report_type} 報表元數據")
                    return metadata[0]
                else:
                    self._log_info(f"未找到 {report_type} 報表元數據")
                    return {}
            else:
                self._log_error(f"獲取報表元數據失敗: {result.get('error')}")
                return {}
                
        except Exception as e:
            self._log_error(f"獲取報表元數據異常: {str(e)}")
            return {}
    
    def save_processing_result(self, result_data: Dict[str, Any]) -> bool:
        """保存處理結果"""
        try:
            self._log_info("保存處理結果")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "insert",
                "table": "processing_results",
                "data": result_data
            })
            
            if result.get("success"):
                self._log_info("處理結果保存成功")
                return True
            else:
                self._log_error(f"保存處理結果失敗: {result.get('error')}")
                return False
                
        except Exception as e:
            self._log_error(f"保存處理結果異常: {str(e)}")
            return False
    
    def get_template_list(self) -> List[Dict[str, Any]]:
        """獲取範本列表"""
        try:
            self._log_info("獲取範本列表")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "select",
                "table": "templates",
                "fields": ["id", "name", "type", "path", "description", "created_date"]
            })
            
            if result.get("success"):
                templates = result.get("data", [])
                self._log_info(f"成功獲取 {len(templates)} 個範本")
                return templates
            else:
                self._log_error(f"獲取範本列表失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"獲取範本列表異常: {str(e)}")
            return []
    
    def close_connection(self) -> None:
        """關閉資料庫連接"""
        try:
            self._log_info("關閉資料庫連接")
            
            # 使用 MCP 資料庫查詢工具
            result = self.registry.call_tool("database_query", {
                "query_type": "close"
            })
            
            if result.get("success"):
                self._log_info("資料庫連接已關閉")
            else:
                self._log_error(f"關閉資料庫連接失敗: {result.get('error')}")
                
        except Exception as e:
            self._log_error(f"關閉資料庫連接異常: {str(e)}")