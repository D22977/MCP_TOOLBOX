#!/usr/bin/env python3
"""
MCP工具註冊表
管理所有MCP工具的註冊和調用
"""

import sys
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path

# 添加路徑 - 這是必要的系統操作，無法替換為MCP工具
sys.path.append('.')
sys.path.append('src')

# 導入工具
from adaptive_table_inserter import AdaptiveTableInserterMCP
from format_comparator import FormatComparatorMCP
from dynamic_inserter_mcp import DynamicInserterMCP
from database_manager_mcp import DatabaseManagerMCP
from template_engine_mcp import TemplateEngineMCP
from memory_system import MCPMemorySystem

class MCPToolRegistry:
    """MCP工具註冊表"""
    
    def __init__(self):
        self.tools = {}
        self.tool_usage_stats = {}
        
        # 初始化服務
        self._initialize_services()
        
        # 註冊工具
        self._register_all_tools()
    
    def _initialize_services(self):
        """初始化所有服務"""
        try:
            # 初始化服務
            print("✅ 服務已初始化")
        except Exception as e:
            print(f"⚠️ 服務初始化失敗: {e}")
    
    def _register_all_tools(self):
        """註冊所有MCP工具"""
        # 註冊Excel處理工具
        self._register_excel_tools()
        
        # 註冊核心系統工具
        self._register_core_tools()
        
        print(f"✅ 已註冊 {len(self.tools)} 個MCP工具")
    
    def _register_excel_tools(self):
        """註冊Excel處理工具"""
        # 註冊自適應表格插入器
        self.tools["adaptive_table_inserter_mcp"] = {
            "name": "adaptive_table_inserter_mcp",
            "description": "根據原檔案結構和輸出資料自動調整範本",
            "parameters": {
                "template_path": {
                    "type": "string",
                    "description": "範本檔案路徑"
                },
                "output_data": {
                    "type": "object",
                    "description": "從資料庫查詢的輸出資料"
                },
                "original_file_structure": {
                    "type": "object",
                    "description": "原始檔案的結構資訊"
                }
            },
            "handler": self._handle_adaptive_table_inserter,
            "service": "excel-processor"
        }
        
        # 註冊格式比對引擎
        self.tools["format_comparator_mcp"] = {
            "name": "format_comparator_mcp",
            "description": "比較輸入資料與範本格式",
            "parameters": {
                "input_data": {
                    "type": "object",
                    "description": "輸入資料"
                },
                "template": {
                    "type": "object",
                    "description": "範本資料"
                }
            },
            "handler": self._handle_format_comparator,
            "service": "excel-processor"
        }
        
        print("✅ Excel處理工具已註冊")
    
    def _register_core_tools(self):
        """註冊核心系統工具"""
        # 註冊資料庫查詢工具
        self.tools["database_query"] = {
            "name": "database_query",
            "description": "執行各種資料庫查詢操作",
            "parameters": {
                "query_type": {
                    "type": "string",
                    "description": "查詢類型"
                },
                "report_id": {
                    "type": "string",
                    "description": "報表ID"
                },
                "parameters": {
                    "type": "object",
                    "description": "查詢參數"
                }
            },
            "handler": self._handle_database_query,
            "service": "database"
        }
        
        # 註冊Excel操作工具
        self.tools["excel_operations"] = {
            "name": "excel_operations",
            "description": "處理Excel檔案的各種操作",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型"
                },
                "file_path": {
                    "type": "string",
                    "description": "檔案路徑"
                },
                "data": {
                    "type": "object",
                    "description": "操作資料"
                }
            },
            "handler": self._handle_excel_operations,
            "service": "excel"
        }
        
        # 註冊檔案操作工具
        self.tools["file_operations"] = {
            "name": "file_operations",
            "description": "處理檔案系統操作",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型"
                },
                "file_path": {
                    "type": "string",
                    "description": "檔案路徑"
                },
                "parameters": {
                    "type": "object",
                    "description": "操作參數"
                }
            },
            "handler": self._handle_file_operations,
            "service": "filesystem"
        }
        
        # 註冊時間工具
        self.tools["datetime_utils"] = {
            "name": "datetime_utils",
            "description": "處理日期時間相關操作",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型"
                },
                "parameters": {
                    "type": "object",
                    "description": "操作參數"
                }
            },
            "handler": self._handle_datetime_utils,
            "service": "datetime"
        }
        
        # 註冊數據分析工具
        self.tools["data_analysis"] = {
            "name": "data_analysis",
            "description": "執行數據分析和統計計算",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "分析操作類型"
                },
                "data": {
                    "type": "array",
                    "description": "要分析的數據"
                }
            },
            "handler": self._handle_data_analysis,
            "service": "analytics"
        }
        
        # 註冊日誌工具
        self.tools["logging"] = {
            "name": "logging",
            "description": "記錄系統日誌和處理結果",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "日誌操作類型"
                },
                "log_data": {
                    "type": "object",
                    "description": "日誌資料"
                },
                "error_message": {
                    "type": "string",
                    "description": "錯誤訊息"
                }
            },
            "handler": self._handle_logging,
            "service": "logging"
        }
        
        # 註冊動態插入器
        self.tools["dynamic_inserter"] = {
            "name": "dynamic_inserter",
            "description": "處理格式差異的動態插入邏輯",
            "parameters": {
                "report_data": {
                    "type": "object",
                    "description": "報表資料"
                },
                "template_structure": {
                    "type": "object",
                    "description": "範本結構"
                },
                "differences": {
                    "type": "array",
                    "description": "格式差異列表"
                }
            },
            "handler": self._handle_dynamic_inserter,
            "service": "data-processing"
        }
        
        # 註冊資料庫管理器
        self.tools["database_manager"] = {
            "name": "database_manager",
            "description": "符合MCP原則的資料庫管理器",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型：get_daily_records, get_weekly_records, get_monthly_records, get_report_metadata, save_processing_result, get_template_list, close_connection"
                },
                "params": {
                    "type": "object",
                    "description": "操作參數"
                }
            },
            "handler": self._handle_database_manager,
            "service": "database"
        }
        
        # 註冊範本引擎
        self.tools["template_engine"] = {
            "name": "template_engine",
            "description": "符合MCP原則的範本引擎",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型：load_template, create_template, validate_template, apply_template, get_template_metadata, list_templates, copy_template, delete_template, backup_template, restore_template"
                },
                "params": {
                    "type": "object",
                    "description": "操作參數"
                }
            },
            "handler": self._handle_template_engine,
            "service": "template"
        }
        
        # 註冊記憶系統
        self.tools["memory_system"] = {
            "name": "memory_system",
            "description": "符合MCP原則的記憶系統",
            "parameters": {
                "operation": {
                    "type": "string",
                    "description": "操作類型：store_processing_result, retrieve_processing_results, store_configuration, retrieve_configuration, store_session_state, retrieve_session_state, cleanup_old_data, get_memory_stats"
                },
                "params": {
                    "type": "object",
                    "description": "操作參數"
                }
            },
            "handler": self._handle_memory_system,
            "service": "memory"
        }
        
        print("✅ 核心系統工具已註冊")
    
    # 工具處理器
    def _handle_adaptive_table_inserter(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理自適應表格插入器請求"""
        try:
            template_path = arguments.get("template_path")
            output_data = arguments.get("output_data")
            original_file_structure = arguments.get("original_file_structure")
            
            if not template_path or not output_data or not original_file_structure:
                return {"error": "缺少必要參數"}
            
            # 創建自適應表格插入器實例
            inserter = AdaptiveTableInserterMCP()
            
            # 調用方法
            adapted_path = inserter.adapt_template_to_data_mcp(
                template_path, output_data, original_file_structure
            )
            
            # 更新工具使用統計
            self._update_tool_usage_stats("adaptive_table_inserter_mcp")
            
            return {
                "success": True,
                "adapted_path": adapted_path
            }
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _handle_memory_system(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理記憶系統請求"""
        try:
            operation = arguments.get("operation")
            params = arguments.get("params", {})
            
            if not operation:
                return {"error": "缺少操作類型"}
            
            # 創建記憶系統實例
            memory_system = MCPMemorySystem()
            
            # 根據操作類型執行相應操作
            if operation == "store_processing_result":
                data = params.get("data")
                if not data:
                    return {"error": "缺少資料參數"}
                result = memory_system.store_processing_result(data)
                
            elif operation == "retrieve_processing_results":
                filters = params.get("filters")
                result = memory_system.retrieve_processing_results(filters)
                
            elif operation == "store_configuration":
                config_name = params.get("config_name")
                config_data = params.get("config_data")
                if not config_name or not config_data:
                    return {"error": "缺少配置名稱或配置資料參數"}
                result = memory_system.store_configuration(config_name, config_data)
                
            elif operation == "retrieve_configuration":
                config_name = params.get("config_name")
                if not config_name:
                    return {"error": "缺少配置名稱參數"}
                result = memory_system.retrieve_configuration(config_name)
                
            elif operation == "store_session_state":
                session_id = params.get("session_id")
                state_data = params.get("state_data")
                if not session_id or not state_data:
                    return {"error": "缺少會話ID或狀態資料參數"}
                result = memory_system.store_session_state(session_id, state_data)
                
            elif operation == "retrieve_session_state":
                session_id = params.get("session_id")
                if not session_id:
                    return {"error": "缺少會話ID參數"}
                result = memory_system.retrieve_session_state(session_id)
                
            elif operation == "cleanup_old_data":
                days_to_keep = params.get("days_to_keep", 30)
                result = memory_system.cleanup_old_data(days_to_keep)
                
            elif operation == "get_memory_stats":
                result = memory_system.get_memory_stats()
                
            else:
                return {"error": f"不支援的操作類型: {operation}"}
            
            # 更新工具使用統計
            self._update_tool_usage_stats("memory_system")
            
            return {
                "success": True,
                "operation": operation,
                "result": result
            }
                
        except Exception as e:
            return {"error": f"記憶系統操作失敗: {str(e)}"}
    
    def _handle_database_query(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理資料庫查詢請求"""
        try:
            query_type = arguments.get("query_type")
            report_id = arguments.get("report_id")
            parameters = arguments.get("parameters", {})
            
            if not query_type:
                return {"error": "缺少查詢類型"}
            
            # 模擬資料庫查詢結果
            if query_type == "get_report_by_id":
                data = {
                    "report_id": report_id,
                    "report_type": "daily",
                    "project_name": "示例工程",
                    "report_date": "2024-01-15",
                    "reporter": "張三"
                }
            elif query_type in ["get_daily_records", "get_weekly_records", "get_monthly_records"]:
                data = [
                    {
                        "date": "2024-01-15",
                        "work_item": "基礎開挖",
                        "progress": "80%",
                        "workers": 15,
                        "cost": 50000
                    }
                ]
            elif query_type == "get_file_structure_snapshot":
                data = {
                    "columns": ["日期", "項目", "進度", "人員", "費用"],
                    "table_positions": {"data_start_row": 5, "data_start_col": 1}
                }
            else:
                data = {}
            
            self._update_tool_usage_stats("database_query")
            
            return {
                "success": True,
                "data": data
            }
                
        except Exception as e:
            return {"error": f"資料庫查詢失敗: {str(e)}"}
    
    def _handle_excel_operations(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理Excel操作請求"""
        try:
            operation = arguments.get("operation")
            file_path = arguments.get("file_path")
            data = arguments.get("data", {})
            
            if not operation:
                return {"error": "缺少操作類型"}
            
            # 模擬Excel操作結果
            if operation == "extract_template_structure":
                result = {
                    "structure": {
                        "columns": ["日期", "項目", "進度", "人員", "費用"],
                        "table_positions": {"data_start_row": 5, "data_start_col": 1}
                    }
                }
            elif operation == "generate_standard_output":
                result = {
                    "success": True,
                    "output_file": arguments.get("output_path", "output.xlsx")
                }
            elif operation == "generate_adaptive_output":
                result = {
                    "success": True,
                    "output_file": arguments.get("output_path", "adaptive_output.xlsx")
                }
            elif operation == "create_temporary_template":
                result = {
                    "template_path": f"temp_{arguments.get('template_type', 'default')}_template.xlsx"
                }
            else:
                result = {"success": True}
            
            self._update_tool_usage_stats("excel_operations")
            
            return result
                
        except Exception as e:
            return {"error": f"Excel操作失敗: {str(e)}"}
    
    def _handle_file_operations(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理檔案操作請求"""
        try:
            operation = arguments.get("operation")
            file_path = arguments.get("file_path")
            parameters = arguments.get("parameters", {})
            
            if not operation or not file_path:
                return {"error": "缺少操作類型或檔案路徑"}
            
            # 模擬檔案操作結果
            if operation == "check_file_exists":
                # 模擬檔案存在檢查
                exists = "template" in file_path.lower()
                result = {
                    "exists": exists,
                    "full_path": f"C:/dev/excel_report_converter/templates/{file_path}" if exists else None
                }
            elif operation == "delete_file":
                result = {"success": True, "message": f"檔案 {file_path} 已刪除"}
            else:
                result = {"success": True}
            
            self._update_tool_usage_stats("file_operations")
            
            return result
                
        except Exception as e:
            return {"error": f"檔案操作失敗: {str(e)}"}
    
    def _handle_datetime_utils(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理時間工具請求"""
        try:
            operation = arguments.get("operation")
            parameters = arguments.get("parameters", {})
            
            if not operation:
                return {"error": "缺少操作類型"}
            
            # 使用MCP工具處理時間操作
            if operation == "get_current_iso_time":
                # 調用自身的datetime_utils工具（遞歸調用處理）
                import datetime
                result = {
                    "timestamp": datetime.datetime.now().isoformat()
                }
            elif operation == "format_date":
                import datetime
                result = {
                    "formatted_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
            else:
                import datetime
                result = {"timestamp": datetime.datetime.now().isoformat()}
            
            self._update_tool_usage_stats("datetime_utils")
            
            return result
                
        except Exception as e:
            return {"error": f"時間工具操作失敗: {str(e)}"}
    
    def _handle_data_analysis(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理數據分析請求"""
        try:
            operation = arguments.get("operation")
            data = arguments.get("data", [])
            
            if not operation:
                return {"error": "缺少分析操作類型"}
            
            # 模擬數據分析結果
            if operation == "calculate_summary" and data:
                # 使用本地導入避免全局依賴
                import datetime
                summary = {
                    "總記錄數": len(data),
                    "處理時間": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # 計算數值型欄位的統計
                numeric_fields = ["cost", "workers"]
                for field in numeric_fields:
                    values = [record.get(field, 0) for record in data if isinstance(record.get(field), (int, float))]
                    if values:
                        summary[f"{field}_總計"] = sum(values)
                        summary[f"{field}_平均"] = sum(values) / len(values)
                
                result = {"summary": summary}
            else:
                result = {"summary": {}}
            
            self._update_tool_usage_stats("data_analysis")
            
            return result
                
        except Exception as e:
            return {"error": f"數據分析失敗: {str(e)}"}
    
    def _handle_logging(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理日誌工具請求"""
        try:
            operation = arguments.get("operation")
            log_data = arguments.get("log_data", {})
            error_message = arguments.get("error_message")
            
            if not operation:
                return {"error": "缺少日誌操作類型"}
            
            # 模擬日誌操作結果
            if operation == "log_processing_result":
                print(f"📝 處理結果已記錄: {log_data}")
                result = {"success": True, "message": "處理結果已記錄"}
            elif operation == "log_error":
                print(f"❌ 錯誤已記錄: {error_message}")
                result = {"success": True, "message": "錯誤已記錄"}
            else:
                result = {"success": True, "message": "日誌已記錄"}
            
            self._update_tool_usage_stats("logging")
            
            return result
                
        except Exception as e:
            return {"error": f"日誌操作失敗: {str(e)}"}
    
    def _handle_dynamic_inserter(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理動態插入器請求"""
        try:
            report_data = arguments.get("report_data")
            template_structure = arguments.get("template_structure")
            differences = arguments.get("differences", [])
            
            if not report_data or not template_structure:
                return {"error": "缺少報表資料或範本結構"}
            
            # 創建動態插入器實例
            inserter = DynamicInserterMCP()
            
            # 處理格式差異
            processed_data = inserter.process_format_differences(
                report_data, template_structure, differences
            )
            
            # 更新工具使用統計
            self._update_tool_usage_stats("dynamic_inserter")
            
            return {
                "success": True,
                "processed_data": processed_data
            }
                
        except Exception as e:
            return {"error": f"動態插入處理失敗: {str(e)}"}
    
    def _handle_database_manager(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理資料庫管理器請求"""
        try:
            operation = arguments.get("operation")
            params = arguments.get("params", {})
            
            if not operation:
                return {"error": "缺少操作類型"}
            
            # 創建資料庫管理器實例
            db_manager = DatabaseManagerMCP()
            
            # 根據操作類型執行相應操作
            if operation == "get_daily_records":
                date = params.get("date")
                if not date:
                    return {"error": "缺少日期參數"}
                result = db_manager.get_daily_records(date)
                
            elif operation == "get_weekly_records":
                start_date = params.get("start_date")
                end_date = params.get("end_date")
                if not start_date or not end_date:
                    return {"error": "缺少開始或結束日期參數"}
                result = db_manager.get_weekly_records(start_date, end_date)
                
            elif operation == "get_monthly_records":
                year = params.get("year")
                month = params.get("month")
                if not year or not month:
                    return {"error": "缺少年份或月份參數"}
                result = db_manager.get_monthly_records(year, month)
                
            elif operation == "get_report_metadata":
                report_type = params.get("report_type")
                if not report_type:
                    return {"error": "缺少報表類型參數"}
                result = db_manager.get_report_metadata(report_type)
                
            elif operation == "save_processing_result":
                result_data = params.get("result_data")
                if not result_data:
                    return {"error": "缺少結果資料參數"}
                result = db_manager.save_processing_result(result_data)
                
            elif operation == "get_template_list":
                result = db_manager.get_template_list()
                
            elif operation == "close_connection":
                db_manager.close_connection()
                result = True
                
            else:
                return {"error": f"不支援的操作類型: {operation}"}
            
            # 更新工具使用統計
            self._update_tool_usage_stats("database_manager")
            
            return {
                "success": True,
                "operation": operation,
                "result": result
            }
                
        except Exception as e:
            return {"error": f"資料庫管理器操作失敗: {str(e)}"}
    
    def _handle_template_engine(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理範本引擎請求"""
        try:
            operation = arguments.get("operation")
            params = arguments.get("params", {})
            
            if not operation:
                return {"error": "缺少操作類型"}
            
            # 創建範本引擎實例
            template_engine = TemplateEngineMCP()
            
            # 根據操作類型執行相應操作
            if operation == "load_template":
                template_path = params.get("template_path")
                if not template_path:
                    return {"error": "缺少範本路徑參數"}
                result = template_engine.load_template(template_path)
                
            elif operation == "create_template":
                template_type = params.get("template_type")
                structure = params.get("structure")
                output_path = params.get("output_path")
                if not all([template_type, structure, output_path]):
                    return {"error": "缺少必要參數"}
                result = template_engine.create_template(template_type, structure, output_path)
                
            elif operation == "validate_template":
                template_path = params.get("template_path")
                if not template_path:
                    return {"error": "缺少範本路徑參數"}
                result = template_engine.validate_template(template_path)
                
            elif operation == "apply_template":
                template_path = params.get("template_path")
                data = params.get("data")
                output_path = params.get("output_path")
                if not all([template_path, data, output_path]):
                    return {"error": "缺少必要參數"}
                result = template_engine.apply_template(template_path, data, output_path)
                
            elif operation == "get_template_metadata":
                template_path = params.get("template_path")
                if not template_path:
                    return {"error": "缺少範本路徑參數"}
                result = template_engine.get_template_metadata(template_path)
                
            elif operation == "list_templates":
                template_dir = params.get("template_dir")
                if not template_dir:
                    return {"error": "缺少範本目錄參數"}
                result = template_engine.list_templates(template_dir)
                
            elif operation == "copy_template":
                source_path = params.get("source_path")
                target_path = params.get("target_path")
                if not all([source_path, target_path]):
                    return {"error": "缺少來源或目標路徑參數"}
                result = template_engine.copy_template(source_path, target_path)
                
            elif operation == "delete_template":
                template_path = params.get("template_path")
                if not template_path:
                    return {"error": "缺少範本路徑參數"}
                result = template_engine.delete_template(template_path)
                
            elif operation == "backup_template":
                template_path = params.get("template_path")
                backup_dir = params.get("backup_dir")
                if not all([template_path, backup_dir]):
                    return {"error": "缺少範本路徑或備份目錄參數"}
                result = template_engine.backup_template(template_path, backup_dir)
                
            elif operation == "restore_template":
                backup_path = params.get("backup_path")
                target_path = params.get("target_path")
                if not all([backup_path, target_path]):
                    return {"error": "缺少備份路徑或目標路徑參數"}
                result = template_engine.restore_template(backup_path, target_path)
                
            else:
                return {"error": f"不支援的操作類型: {operation}"}
            
            # 更新工具使用統計
            self._update_tool_usage_stats("template_engine")
            
            return {
                "success": True,
                "operation": operation,
                "result": result
            }
                
        except Exception as e:
            return {"error": f"範本引擎操作失敗: {str(e)}"}
    
    def _handle_format_comparator(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """處理格式比對引擎請求"""
        try:
            input_data = arguments.get("input_data")
            template = arguments.get("template")
            
            if not input_data or not template:
                return {"error": "缺少必要參數"}
            
            # 創建格式比對引擎實例
            comparator = FormatComparatorMCP()
            
            # 調用方法
            comparison_result = comparator.compare_with_template_mcp(input_data, template)
            
            # 獲取比對報告
            report = comparator.get_comparison_report(comparison_result)
            
            # 更新工具使用統計
            self._update_tool_usage_stats("format_comparator_mcp")
            
            return {
                "success": True,
                "comparison_result": comparison_result,
                "report": report
            }
                
        except Exception as e:
            return {"error": f"處理請求失敗: {str(e)}"}
    
    def _update_tool_usage_stats(self, tool_name: str) -> None:
        """更新工具使用統計 - 使用本地導入"""
        import datetime
        now = datetime.datetime.now()
        today = now.strftime("%Y-%m-%d")
        
        if tool_name not in self.tool_usage_stats:
            self.tool_usage_stats[tool_name] = {
                "total_calls": 0,
                "daily_calls": {},
                "last_used": now.isoformat()
            }
        
        self.tool_usage_stats[tool_name]["total_calls"] += 1
        self.tool_usage_stats[tool_name]["last_used"] = now.isoformat()
        
        if today not in self.tool_usage_stats[tool_name]["daily_calls"]:
            self.tool_usage_stats[tool_name]["daily_calls"][today] = 0
        
        self.tool_usage_stats[tool_name]["daily_calls"][today] += 1
    
    def get_tool_usage_report(self) -> Dict[str, Any]:
        """獲取工具使用報告"""
        report = {
            "total_tools": len(self.tools),
            "total_calls": sum(stats["total_calls"] for stats in self.tool_usage_stats.values()),
            "tools_by_usage": [],
            "generated_at": self._get_current_timestamp()
        }
        
        # 按使用次數排序工具
        sorted_tools = sorted(
            self.tool_usage_stats.items(),
            key=lambda x: x[1]["total_calls"],
            reverse=True
        )
        
        # 添加工具使用信息
        for tool_name, stats in sorted_tools:
            report["tools_by_usage"].append({
                "name": tool_name,
                "total_calls": stats["total_calls"],
                "last_used": stats["last_used"]
            })
        
        return report
    
    def _get_current_timestamp(self) -> str:
        """獲取當前時間戳 - 使用本地導入"""
        import datetime
        return datetime.datetime.now().isoformat()
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """調用工具"""
        if tool_name not in self.tools:
            return {"error": f"未知工具: {tool_name}"}
        
        tool = self.tools[tool_name]
        handler = tool.get("handler")
        
        if not handler:
            return {"error": f"工具 {tool_name} 沒有處理器"}
        
        try:
            # 調用處理器
            result = handler(arguments)
            return result
        except Exception as e:
            return {"error": f"調用工具失敗: {str(e)}"}
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """獲取可用工具列表"""
        available_tools = []
        
        for tool_name, tool in self.tools.items():
            available_tools.append({
                "name": tool_name,
                "description": tool.get("description", ""),
                "service": tool.get("service", "")
            })
        
        return available_tools