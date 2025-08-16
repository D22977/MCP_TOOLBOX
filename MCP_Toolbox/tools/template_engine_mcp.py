# -*- coding: utf-8 -*-
"""
範本引擎 MCP 版本
符合 MCP 原則：100% MCP 工具驅動，0% Python 標準庫
"""

from typing import Dict, List, Any, Optional
from mcp_tool_registry import MCPToolRegistry

class TemplateEngineMCP:
    """符合 MCP 原則的範本引擎"""
    
    def __init__(self):
        """初始化範本引擎"""
        self.registry = MCPToolRegistry()
        self._log_info("TemplateEngineMCP 初始化完成")
    
    def _log_info(self, message: str) -> None:
        """記錄資訊日誌"""
        self.registry.call_tool("logging", {
            "level": "info",
            "message": message,
            "component": "TemplateEngineMCP"
        })
    
    def _log_error(self, message: str) -> None:
        """記錄錯誤日誌"""
        self.registry.call_tool("logging", {
            "level": "error",
            "message": message,
            "component": "TemplateEngineMCP"
        })
    
    def load_template(self, template_path: str) -> Dict[str, Any]:
        """載入範本"""
        try:
            self._log_info(f"載入範本: {template_path}")
            
            # 檢查範本檔案是否存在
            file_check = self.registry.call_tool("file_operations", {
                "operation": "exists",
                "path": template_path
            })
            
            if not file_check.get("success") or not file_check.get("exists"):
                self._log_error(f"範本檔案不存在: {template_path}")
                return {}
            
            # 使用 Excel 操作工具讀取範本結構
            result = self.registry.call_tool("excel_operations", {
                "operation": "read_template",
                "file_path": template_path
            })
            
            if result.get("success"):
                template_data = result.get("template_data", {})
                self._log_info(f"成功載入範本: {template_path}")
                return template_data
            else:
                self._log_error(f"載入範本失敗: {result.get('error')}")
                return {}
                
        except Exception as e:
            self._log_error(f"載入範本異常: {str(e)}")
            return {}
    
    def create_template(self, template_type: str, structure: Dict[str, Any], 
                       output_path: str) -> bool:
        """創建新範本"""
        try:
            self._log_info(f"創建範本: {template_type} -> {output_path}")
            
            # 使用 Excel 操作工具創建範本
            result = self.registry.call_tool("excel_operations", {
                "operation": "create_template",
                "template_type": template_type,
                "structure": structure,
                "output_path": output_path
            })
            
            if result.get("success"):
                self._log_info(f"成功創建範本: {output_path}")
                return True
            else:
                self._log_error(f"創建範本失敗: {result.get('error')}")
                return False
                
        except Exception as e:
            self._log_error(f"創建範本異常: {str(e)}")
            return False
    
    def validate_template(self, template_path: str) -> Dict[str, Any]:
        """驗證範本"""
        try:
            self._log_info(f"驗證範本: {template_path}")
            
            # 載入範本
            template_data = self.load_template(template_path)
            if not template_data:
                return {
                    "valid": False,
                    "errors": ["無法載入範本"]
                }
            
            # 使用數據分析工具驗證範本結構
            result = self.registry.call_tool("data_analysis", {
                "operation": "validate_template",
                "template_data": template_data
            })
            
            if result.get("success"):
                validation_result = result.get("validation", {})
                self._log_info(f"範本驗證完成: {template_path}")
                return validation_result
            else:
                self._log_error(f"範本驗證失敗: {result.get('error')}")
                return {
                    "valid": False,
                    "errors": [result.get("error", "驗證失敗")]
                }
                
        except Exception as e:
            self._log_error(f"範本驗證異常: {str(e)}")
            return {
                "valid": False,
                "errors": [f"驗證異常: {str(e)}"]
            }
    
    def apply_template(self, template_path: str, data: Dict[str, Any], 
                      output_path: str) -> bool:
        """應用範本生成檔案"""
        try:
            self._log_info(f"應用範本: {template_path} -> {output_path}")
            
            # 使用 Excel 操作工具應用範本
            result = self.registry.call_tool("excel_operations", {
                "operation": "apply_template",
                "template_path": template_path,
                "data": data,
                "output_path": output_path
            })
            
            if result.get("success"):
                self._log_info(f"成功應用範本生成檔案: {output_path}")
                return True
            else:
                self._log_error(f"應用範本失敗: {result.get('error')}")
                return False
                
        except Exception as e:
            self._log_error(f"應用範本異常: {str(e)}")
            return False
    
    def get_template_metadata(self, template_path: str) -> Dict[str, Any]:
        """獲取範本元數據"""
        try:
            self._log_info(f"獲取範本元數據: {template_path}")
            
            # 使用 Excel 操作工具獲取元數據
            result = self.registry.call_tool("excel_operations", {
                "operation": "get_metadata",
                "file_path": template_path
            })
            
            if result.get("success"):
                metadata = result.get("metadata", {})
                
                # 添加檔案資訊
                file_info = self.registry.call_tool("file_operations", {
                    "operation": "get_info",
                    "path": template_path
                })
                
                if file_info.get("success"):
                    metadata.update(file_info.get("info", {}))
                
                self._log_info(f"成功獲取範本元數據: {template_path}")
                return metadata
            else:
                self._log_error(f"獲取範本元數據失敗: {result.get('error')}")
                return {}
                
        except Exception as e:
            self._log_error(f"獲取範本元數據異常: {str(e)}")
            return {}
    
    def list_templates(self, template_dir: str) -> List[Dict[str, Any]]:
        """列出範本目錄中的所有範本"""
        try:
            self._log_info(f"列出範本目錄: {template_dir}")
            
            # 使用檔案操作工具列出目錄內容
            result = self.registry.call_tool("file_operations", {
                "operation": "list_files",
                "directory": template_dir,
                "pattern": "*.xlsx"
            })
            
            if result.get("success"):
                files = result.get("files", [])
                templates = []
                
                for file_path in files:
                    metadata = self.get_template_metadata(file_path)
                    if metadata:
                        templates.append({
                            "path": file_path,
                            "metadata": metadata
                        })
                
                self._log_info(f"找到 {len(templates)} 個範本")
                return templates
            else:
                self._log_error(f"列出範本目錄失敗: {result.get('error')}")
                return []
                
        except Exception as e:
            self._log_error(f"列出範本目錄異常: {str(e)}")
            return []
    
    def copy_template(self, source_path: str, target_path: str) -> bool:
        """複製範本"""
        try:
            self._log_info(f"複製範本: {source_path} -> {target_path}")
            
            # 使用檔案操作工具複製檔案
            result = self.registry.call_tool("file_operations", {
                "operation": "copy",
                "source": source_path,
                "target": target_path
            })
            
            if result.get("success"):
                self._log_info(f"成功複製範本: {target_path}")
                return True
            else:
                self._log_error(f"複製範本失敗: {result.get('error')}")
                return False
                
        except Exception as e:
            self._log_error(f"複製範本異常: {str(e)}")
            return False
    
    def delete_template(self, template_path: str) -> bool:
        """刪除範本"""
        try:
            self._log_info(f"刪除範本: {template_path}")
            
            # 使用檔案操作工具刪除檔案
            result = self.registry.call_tool("file_operations", {
                "operation": "delete",
                "path": template_path
            })
            
            if result.get("success"):
                self._log_info(f"成功刪除範本: {template_path}")
                return True
            else:
                self._log_error(f"刪除範本失敗: {result.get('error')}")
                return False
                
        except Exception as e:
            self._log_error(f"刪除範本異常: {str(e)}")
            return False
    
    def backup_template(self, template_path: str, backup_dir: str) -> Optional[str]:
        """備份範本"""
        try:
            self._log_info(f"備份範本: {template_path}")
            
            # 獲取當前時間作為備份檔名
            time_result = self.registry.call_tool("datetime_utils", {
                "operation": "get_timestamp"
            })
            
            timestamp = time_result.get("timestamp", "unknown")
            
            # 構建備份檔案路徑
            file_info = self.registry.call_tool("file_operations", {
                "operation": "get_info",
                "path": template_path
            })
            
            if file_info.get("success"):
                filename = file_info.get("info", {}).get("name", "template.xlsx")
                backup_filename = f"{timestamp}_{filename}"
                backup_path = f"{backup_dir}/{backup_filename}"
                
                # 複製檔案到備份目錄
                if self.copy_template(template_path, backup_path):
                    self._log_info(f"成功備份範本: {backup_path}")
                    return backup_path
                else:
                    self._log_error("備份範本失敗")
                    return None
            else:
                self._log_error(f"獲取檔案資訊失敗: {file_info.get('error')}")
                return None
                
        except Exception as e:
            self._log_error(f"備份範本異常: {str(e)}")
            return None
    
    def restore_template(self, backup_path: str, target_path: str) -> bool:
        """還原範本"""
        try:
            self._log_info(f"還原範本: {backup_path} -> {target_path}")
            
            # 複製備份檔案到目標位置
            if self.copy_template(backup_path, target_path):
                self._log_info(f"成功還原範本: {target_path}")
                return True
            else:
                self._log_error("還原範本失敗")
                return False
                
        except Exception as e:
            self._log_error(f"還原範本異常: {str(e)}")
            return False