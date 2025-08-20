#!/usr/bin/env python3
"""
模板引擎工具 (標準接口實現)
處理文檔模板的生成和應用。
"""

from core.mcp_standard_tool import MCPStandardTool
from typing import Any, Dict, Optional

class TemplateEngine(MCPStandardTool):
    """模板引擎，實現標準工具接口"""

    def __init__(self, name: str = "模板引擎", description: str = "處理文檔模板的生成和應用", config: Optional[Dict[str, Any]] = None):
        super().__init__(name, description, config)
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具，這裡不需要特殊初始化。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        執行模板引擎相關操作。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        params = params or {}
        
        try:
            if task == "load_template":
                template_path = params.get("template_path")
                if not template_path:
                    return {"success": False, "error": "load_template 操作需要 template_path 參數"}
                result = self.load_template(template_path)
                return {"success": True, "data": result}
                
            elif task == "apply_template":
                template = params.get("template")
                data = params.get("data")
                if not all([template, data]):
                    return {"success": False, "error": "apply_template 操作需要 template, data 參數"}
                result = self.apply_template(template, data)
                return {"success": True, "data": result}
                
            elif task == "save_template":
                template = params.get("template")
                output_path = params.get("output_path")
                if not all([template, output_path]):
                    return {"success": False, "error": "save_template 操作需要 template, output_path 參數"}
                result = self.save_template(template, output_path)
                return {"success": True, "data": result}
                
            else:
                return {"success": False, "error": f"不支援的任務: {task}"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}

    def cleanup(self) -> bool:
        """
        清理資源。
        """
        # 模板引擎不需要特殊清理
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

    # --- 以下為原有的 TemplateEngine API 方法 ---
    
    def load_template(self, template_path):
        """載入模板"""
        print(f"[TOOL] 載入模板: {template_path}")
        return f"模擬模板內容 from {template_path}"

    def apply_template(self, template, data):
        """應用模板"""
        print("[TOOL] 應用模板")
        return "模擬生成的文檔"

    def save_template(self, template, output_path):
        """保存模板"""
        print(f"[TOOL] 保存模板到: {output_path}")
        return "模板保存成功"

# 工具實例 (為了兼容舊的導入方式)
template_engine = TemplateEngine()