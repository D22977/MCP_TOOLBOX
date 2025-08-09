#!/usr/bin/env python3
"""
MCP 配置管理器
統一管理所有 MCP 服務器配置，包括 Context7
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

class MCPConfigManager:
    """MCP 配置管理器"""
    
    def __init__(self, config_path: str = "mcp_configs/mcp_config.json"):
        self.config_path = Path(config_path)
        self.kiro_config_path = Path(".kiro/settings/mcp.json")
        self.config_data = {}
        self.kiro_config_data = {}
        
        # 載入配置
        self._load_configs()
    
    def _load_configs(self):
        """載入所有配置檔案"""
        try:
            # 載入專案級配置
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config_data = json.load(f)
                print(f"✅ 載入專案 MCP 配置: {self.config_path}")
            else:
                self.config_data = {"mcpServers": {}}
                print(f"⚠️ 專案 MCP 配置不存在，創建新配置: {self.config_path}")
            
            # 載入 Kiro 級配置
            if self.kiro_config_path.exists():
                with open(self.kiro_config_path, 'r', encoding='utf-8') as f:
                    self.kiro_config_data = json.load(f)
                print(f"✅ 載入 Kiro MCP 配置: {self.kiro_config_path}")
            else:
                self.kiro_config_data = {"mcpServers": {}}
                print(f"⚠️ Kiro MCP 配置不存在")
                
        except Exception as e:
            print(f"❌ 載入 MCP 配置失敗: {e}")
            self.config_data = {"mcpServers": {}}
            self.kiro_config_data = {"mcpServers": {}}
    
    def add_context7_config(self):
        """添加 Context7 配置到專案配置"""
        context7_config = {
            "command": "uvx",
            "args": ["upstash/context7@latest"],
            "env": {
                "CONTEXT7_PROJECT_PATH": ".",
                "CONTEXT7_LOG_LEVEL": "INFO",
                "FASTMCP_LOG_LEVEL": "ERROR"
            },
            "disabled": False,
            "autoApprove": [
                "get_documentation",
                "analyze_code",
                "suggest_improvements",
                "get_project_overview",
                "search_code",
                "explain_function"
            ]
        }
        
        # 添加到專案配置
        if "mcpServers" not in self.config_data:
            self.config_data["mcpServers"] = {}
        
        self.config_data["mcpServers"]["context7"] = context7_config
        print("✅ Context7 配置已添加到專案配置")
        
        return context7_config
    
    def update_enhanced_excel_config(self):
        """更新增強版 Excel 配置以支援 Context7"""
        excel_config = {
            "command": "python",
            "args": ["enhanced_mcp_excel_system.py"],
            "env": {
                "PYTHONPATH": ".",
                "EXCEL_DB_PATH": "excel_reports.db",
                "TEMPLATES_DIR": "templates",
                "DATA_DIR": "data",
                "CONTEXT7_ENABLED": "true"
            },
            "disabled": False,
            "autoApprove": [
                "process_excel_with_adaptation",
                "analyze_format_differences",
                "insert_adaptive_table",
                "get_database_report_data",
                "validate_template_compatibility",
                "get_context7_documentation"
            ]
        }
        
        self.config_data["mcpServers"]["enhanced-excel-converter"] = excel_config
        print("✅ 增強版 Excel 配置已更新")
        
        return excel_config
    
    def get_server_config(self, server_name: str) -> Optional[Dict[str, Any]]:
        """獲取指定服務器的配置"""
        # 先檢查專案配置
        if server_name in self.config_data.get("mcpServers", {}):
            return self.config_data["mcpServers"][server_name]
        
        # 再檢查 Kiro 配置
        if server_name in self.kiro_config_data.get("mcpServers", {}):
            return self.kiro_config_data["mcpServers"][server_name]
        
        return None
    
    def list_all_servers(self) -> Dict[str, Dict[str, Any]]:
        """列出所有可用的 MCP 服務器"""
        all_servers = {}
        
        # 合併配置，專案配置優先
        if "mcpServers" in self.kiro_config_data:
            all_servers.update(self.kiro_config_data["mcpServers"])
        
        if "mcpServers" in self.config_data:
            all_servers.update(self.config_data["mcpServers"])
        
        return all_servers
    
    def is_server_enabled(self, server_name: str) -> bool:
        """檢查服務器是否啟用"""
        config = self.get_server_config(server_name)
        if config:
            return not config.get("disabled", False)
        return False
    
    def enable_server(self, server_name: str):
        """啟用指定服務器"""
        if server_name in self.config_data.get("mcpServers", {}):
            self.config_data["mcpServers"][server_name]["disabled"] = False
            print(f"✅ 已啟用服務器: {server_name}")
        else:
            print(f"⚠️ 服務器不存在於專案配置中: {server_name}")
    
    def disable_server(self, server_name: str):
        """禁用指定服務器"""
        if server_name in self.config_data.get("mcpServers", {}):
            self.config_data["mcpServers"][server_name]["disabled"] = True
            print(f"⚠️ 已禁用服務器: {server_name}")
        else:
            print(f"⚠️ 服務器不存在於專案配置中: {server_name}")
    
    def save_config(self):
        """保存配置到檔案"""
        try:
            # 確保目錄存在
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 保存專案配置
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ MCP 配置已保存: {self.config_path}")
            
        except Exception as e:
            print(f"❌ 保存 MCP 配置失敗: {e}")
    
    def validate_config(self) -> Dict[str, List[str]]:
        """驗證配置的有效性"""
        issues = {
            "errors": [],
            "warnings": []
        }
        
        for server_name, config in self.config_data.get("mcpServers", {}).items():
            # 檢查必要欄位
            if "command" not in config:
                issues["errors"].append(f"{server_name}: 缺少 'command' 欄位")
            
            if "args" not in config:
                issues["warnings"].append(f"{server_name}: 缺少 'args' 欄位")
            
            # 檢查 Context7 特定配置
            if server_name == "context7":
                env = config.get("env", {})
                if "CONTEXT7_PROJECT_PATH" not in env:
                    issues["warnings"].append(f"{server_name}: 建議設置 CONTEXT7_PROJECT_PATH")
        
        return issues
    
    def get_config_summary(self) -> Dict[str, Any]:
        """獲取配置摘要"""
        all_servers = self.list_all_servers()
        enabled_servers = [name for name, config in all_servers.items() 
                          if not config.get("disabled", False)]
        disabled_servers = [name for name, config in all_servers.items() 
                           if config.get("disabled", False)]
        
        return {
            "total_servers": len(all_servers),
            "enabled_servers": len(enabled_servers),
            "disabled_servers": len(disabled_servers),
            "enabled_list": enabled_servers,
            "disabled_list": disabled_servers,
            "has_context7": "context7" in all_servers,
            "context7_enabled": self.is_server_enabled("context7"),
            "config_files": {
                "project_config": str(self.config_path),
                "kiro_config": str(self.kiro_config_path)
            }
        }

def main():
    """測試 MCP 配置管理器"""
    print("🔧 測試 MCP 配置管理器")
    print("=" * 50)
    
    # 初始化管理器
    manager = MCPConfigManager()
    
    # 顯示當前配置摘要
    summary = manager.get_config_summary()
    print("📊 配置摘要:")
    for key, value in summary.items():
        if isinstance(value, list):
            print(f"  {key}: {', '.join(value) if value else '無'}")
        else:
            print(f"  {key}: {value}")
    
    # 添加 Context7 配置
    print("\n🔧 添加 Context7 配置...")
    manager.add_context7_config()
    
    # 更新增強版 Excel 配置
    print("\n🔧 更新增強版 Excel 配置...")
    manager.update_enhanced_excel_config()
    
    # 驗證配置
    print("\n🔍 驗證配置...")
    issues = manager.validate_config()
    if issues["errors"]:
        print("❌ 發現錯誤:")
        for error in issues["errors"]:
            print(f"  - {error}")
    
    if issues["warnings"]:
        print("⚠️ 發現警告:")
        for warning in issues["warnings"]:
            print(f"  - {warning}")
    
    if not issues["errors"] and not issues["warnings"]:
        print("✅ 配置驗證通過")
    
    # 保存配置
    print("\n💾 保存配置...")
    manager.save_config()
    
    # 顯示更新後的摘要
    print("\n📊 更新後的配置摘要:")
    updated_summary = manager.get_config_summary()
    for key, value in updated_summary.items():
        if isinstance(value, list):
            print(f"  {key}: {', '.join(value) if value else '無'}")
        else:
            print(f"  {key}: {value}")

if __name__ == '__main__':
    main()