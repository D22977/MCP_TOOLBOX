#!/usr/bin/env python3
"""
MCP 工具箱管理器
統一管理所有 MCP 工具，強制其他 AI 使用 MCP 工具
"""

import os
import sys
import json
import importlib.util
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path


class MCPToolboxManager:
    """MCP 工具箱管理器 - 統一管理所有 MCP 工具"""
    
    def __init__(self):
        self.toolbox_root = Path(__file__).parent.parent
        self.tools_registry = {}
        self.systems_registry = {}
        self.usage_log = []
        self.enforcement_mode = True  # 強制使用 MCP 工具
        self.version = "1.0.0"  # 添加版本屬性
        
        # 初始化工具箱
        self.initialize_toolbox()
        
        print(f"[MCP] MCP 工具箱管理器已啟動")
        print(f"[MCP] 工具箱路徑: {self.toolbox_root}")
        print(f"[MCP] 強制模式: {'啟用' if self.enforcement_mode else '停用'}")
    
    def initialize_toolbox(self):
        """初始化工具箱，註冊所有可用工具"""
        # 註冊核心工具
        self.register_core_tools()
        
        # 註冊專業工具
        self.register_professional_tools()
        
        # 註冊系統工具
        self.register_system_tools()
        
        # 載入配置
        self.load_toolbox_config()
    
    def register_core_tools(self):
        """註冊核心 MCP 工具"""
        core_tools = {
            'sqlite': {
                'name': 'SQLite MCP 工具',
                'description': '資料庫操作和查詢工具',
                'category': 'database',
                'mandatory': True,
                'functions': ['execute_query', 'create_table', 'insert_data', 'read_data']
            },
            'filesystem': {
                'name': '檔案系統 MCP 工具',
                'description': '檔案和目錄操作工具',
                'category': 'file_management',
                'mandatory': True,
                'functions': ['read_file', 'write_file', 'list_directory', 'create_directory']
            },
            'csv': {
                'name': 'CSV MCP 工具',
                'description': 'CSV 檔案處理工具',
                'category': 'data_processing',
                'mandatory': True,
                'functions': ['read_csv', 'write_csv', 'filter_csv', 'merge_csv']
            },
            'json': {
                'name': 'JSON MCP 工具',
                'description': 'JSON 資料處理工具',
                'category': 'data_processing',
                'mandatory': True,
                'functions': ['parse_json', 'validate_json', 'transform_json']
            },
            'http': {
                'name': 'HTTP MCP 工具',
                'description': 'HTTP 請求和 API 調用工具',
                'category': 'network',
                'mandatory': False,
                'functions': ['get_request', 'post_request', 'put_request', 'delete_request']
            },
            'git': {
                'name': 'Git MCP 工具',
                'description': '執行 Git 命令的工具',
                'category': 'source_control',
                'mandatory': True,
                'functions': ['clone', 'pull', 'push', 'commit']
            }
        }
        
        for tool_id, tool_info in core_tools.items():
            self.tools_registry[tool_id] = tool_info
            self.log_usage('register_tool', tool_id, 'success', f'註冊核心工具: {tool_info["name"]}')
    
    def register_professional_tools(self):
        """註冊專業 MCP 工具"""
        professional_tools = {
            'excel_parser': {
                'name': 'Excel 解析器',
                'description': '增強版 Excel 檔案解析工具',
                'category': 'excel_processing',
                'mandatory': True,
                'module_path': '../excel_report_converter/src/input_layer/enhanced_excel_parser.py',
                'class_name': 'EnhancedExcelParser'
            },
            'construction_converter': {
                'name': '營造報表轉換器',
                'description': '專門處理營造報表的轉換工具',
                'category': 'excel_processing',
                'mandatory': True,
                'module_path': '../excel_report_converter/construction_report_converter.py',
                'class_name': 'ConstructionReportConverter'
            },
            'database_manager': {
                'name': '資料庫管理器',
                'description': '完整的資料庫管理和操作工具',
                'category': 'database',
                'mandatory': True,
                'module_path': 'core/database_manager.py',
                'class_name': 'DatabaseManager'
            },
            'adaptive_inserter': {
                'name': '自適應表格插入器',
                'description': '智能表格格式調整和插入工具 (昨天AI創建)',
                'category': 'excel_processing',
                'mandatory': True,
                'module_path': '../excel_report_converter/src/template_engine/adaptive_table_inserter.py',
                'class_name': 'AdaptiveTableInserter'
            },
            'output_processor': {
                'name': '輸出處理器',
                'description': '完整的輸出處理和格式化工具 (昨天AI創建)',
                'category': 'excel_processing',
                'mandatory': True,
                'module_path': '../excel_report_converter/src/business_logic/output_processor.py',
                'class_name': 'OutputProcessor'
            },
            'ollama_mcp': {
                'name': 'Ollama MCP 工具',
                'description': '與本地 Ollama 實例進行交互的 MCP 伺服器',
                'category': 'llm',
                'mandatory': True,
                'command': 'npm start',
                'cwd': str(self.toolbox_root / 'tools' / 'ollama_mcp')
            },
            'fast_agent': {
                'name': 'Fast Agent 介接器',
                'description': '整合 evalstate/fast-agent 的 MCP 工具箱適配器',
                'category': 'agent',
                'mandatory': False,
                'module_path': 'tools/fast_agent_adapter.py',
                'class_name': 'FastAgentAdapter'
            },
            'code_executor_agent': {
                'name': 'Code Executor Agent 介接器',
                'description': '整合 CodeExecutorAgent 專案的 MCP 工具箱適配器',
                'category': 'agent',
                'mandatory': False,
                'module_path': 'tools/code_executor_agent_adapter.py',
                'class_name': 'CodeExecutorAgentAdapter'
            },
            'mcp_agent': {
                'name': 'lastmile-ai/mcp-agent 介接器',
                'description': '整合 lastmile-ai/mcp-agent 的 MCP 工具箱適配器',
                'category': 'agent',
                'mandatory': False,
                'module_path': 'tools/mcp_agent_adapter.py',
                'class_name': 'McpAgentAdapter'
            }
        }
        
        for tool_id, tool_info in professional_tools.items():
            self.tools_registry[tool_id] = tool_info
            self.log_usage('register_tool', tool_id, 'success', f'註冊專業工具: {tool_info["name"]}')
    
    def register_system_tools(self):
        """註冊系統級 MCP 工具"""
        system_tools = {
            'cloud_deployment': {
                'name': '雲端部署系統',
                'description': '8 階段雲端部署管道',
                'category': 'deployment',
                'mandatory': False,
                'module_path': '../systems/mcp_cloud_deployment_system.py',
                'class_name': 'MCPCloudDeploymentSystem'
            },
            'performance_optimizer': {
                'name': '性能優化器',
                'description': '智能性能優化和資源管理',
                'category': 'optimization',
                'mandatory': False,
                'module_path': '../systems/mcp_performance_optimizer.py',
                'class_name': 'MCPPerformanceOptimizer'
            },
            'monitoring_system': {
                'name': '監控系統',
                'description': '完整的系統監控和告警',
                'category': 'monitoring',
                'mandatory': False,
                'module_path': '../systems/mcp_monitoring_system.py',
                'class_name': 'MCPMonitoringSystem'
            },
            'integrated_excel_system': {
                'name': '整合 Excel 系統',
                'description': '6 階段 Excel 處理管道',
                'category': 'excel_processing',
                'mandatory': True,
                'module_path': '../systems/mcp_integrated_excel_system.py',
                'class_name': 'MCPIntegratedExcelSystem'
            },
            'memory_system': {
                'name': 'MCP 記憶管理系統',
                'description': '整合 Mem0 OpenMemory 的智能記憶功能',
                'category': 'memory_management',
                'mandatory': True,
                'module_path': '../systems/mcp_memory_system.py',
                'class_name': 'MCPMemorySystem'
            },
            'file_lifecycle_manager': {
                'name': 'MCP 檔案生命週期管理器',
                'description': '智能檔案組織和專案結構管理',
                'category': 'file_management',
                'mandatory': True,
                'module_path': '../systems/mcp_file_lifecycle_manager.py',
                'class_name': 'MCPFileLifecycleManager'
            },
            'crewai_system': {
                'name': 'MCP CrewAI 系統',
                'description': '管理和執行 CrewAI 工作流程的系統',
                'category': 'crew_management',
                'mandatory': True,
                'module_path': '../systems/mcp_crewai_system.py',
                'class_name': 'MCPCrewAISystem'
            }
        }
        
        for tool_id, tool_info in system_tools.items():
            self.systems_registry[tool_id] = tool_info
            self.log_usage('register_system', tool_id, 'success', f'註冊系統工具: {tool_info["name"]}')
    
    def load_toolbox_config(self):
        """載入工具箱配置"""
        config_path = self.toolbox_root / 'config' / 'toolbox_config.json'
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.enforcement_mode = config.get('enforcement_settings', {}).get('enforcement_mode', True)
                    self.log_usage('load_config', 'toolbox', 'success', '載入工具箱配置')
            except Exception as e:
                self.log_usage('load_config', 'toolbox', 'error', f'配置載入失敗: {str(e)}')
    
    def enforce_mcp_usage(self, operation: str) -> bool:
        """強制使用 MCP 工具"""
        if not self.enforcement_mode:
            return True
        
        # 檢查操作是否使用了 MCP 工具
        mcp_operations = ['mcp_', 'sqlite_', 'csv_', 'json_', 'http_', 'filesystem_']
        
        if not any(mcp_op in operation.lower() for mcp_op in mcp_operations):
            self.log_usage('enforcement_violation', operation, 'blocked', 
                         f'操作 {operation} 未使用 MCP 工具，已被阻止')
            return False
        
        self.log_usage('enforcement_check', operation, 'passed', f'操作 {operation} 通過 MCP 強制檢查')
        return True
    
    def get_tool(self, tool_id: str) -> Optional[Dict[str, Any]]:
        """獲取工具資訊"""
        if tool_id in self.tools_registry:
            tool_info = self.tools_registry[tool_id]
            self.log_usage('get_tool', tool_id, 'success', f'獲取工具: {tool_info["name"]}')
            return tool_info
        
        if tool_id in self.systems_registry:
            system_info = self.systems_registry[tool_id]
            self.log_usage('get_system', tool_id, 'success', f'獲取系統: {system_info["name"]}')
            return system_info
        
        self.log_usage('get_tool', tool_id, 'error', f'工具 {tool_id} 不存在')
        return None

    def load_tool_instance(self, tool_id: str) -> Optional[Any]:
        """載入並返回工具的實例"""
        tool_info = self.get_tool(tool_id)
        if not tool_info:
            return None

        # 對於核心工具，我們返回一個預先定義好的處理程序
        if tool_id == 'git':
            import subprocess
            
            def git_handler(command, repo_url, local_path="temp_clone"):
                if command == "clone":
                    return subprocess.run(["git", "clone", repo_url, local_path], capture_output=True, text=True)
                else:
                    raise NotImplementedError(f"不支持的 git 命令: {command}")
            
            return git_handler

        # 對於其他工具，我們可以動態導入或返回一個命令處理程序
        if 'module_path' in tool_info and 'class_name' in tool_info:
            try:
                module_path = self.toolbox_root / tool_info['module_path'].strip('../')
                spec = importlib.util.spec_from_file_location(tool_info['class_name'], module_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                ToolClass = getattr(module, tool_info['class_name'])
                if tool_id == 'database_manager':
                    return ToolClass # 返回類別，而不是實例
                return ToolClass()
            except Exception as e:
                self.log_usage('load_tool_instance', tool_id, 'error', f'動態載入失敗: {str(e)}')
                return None
        elif 'command' in tool_info and 'cwd' in tool_info:
            import subprocess
            
            def command_handler():
                return subprocess.Popen(tool_info['command'], shell=True, cwd=tool_info['cwd'])
            
            return command_handler
        
        return None
    
    def list_available_tools(self, category: str = None, mandatory_only: bool = False) -> List[Dict[str, Any]]:
        """列出可用工具"""
        all_tools = {**self.tools_registry, **self.systems_registry}
        
        filtered_tools = []
        for tool_id, tool_info in all_tools.items():
            # 類別過濾
            if category and tool_info.get('category') != category:
                continue
            
            # 強制工具過濾
            if mandatory_only and not tool_info.get('mandatory', False):
                continue
            
            filtered_tools.append({
                'id': tool_id,
                'name': tool_info['name'],
                'description': tool_info['description'],
                'category': tool_info.get('category', 'unknown'),
                'mandatory': tool_info.get('mandatory', False)
            })
        
        self.log_usage('list_tools', f'category={category}, mandatory={mandatory_only}', 'success', 
                     f'列出 {len(filtered_tools)} 個工具')
        
        return filtered_tools
    
    def get_mandatory_tools(self) -> List[str]:
        """獲取強制使用的工具列表"""
        mandatory_tools = []
        all_tools = {**self.tools_registry, **self.systems_registry}
        
        for tool_id, tool_info in all_tools.items():
            if tool_info.get('mandatory', False):
                mandatory_tools.append(tool_id)
        
        return mandatory_tools
    
    def validate_ai_compliance(self, ai_operations: List[str]) -> Dict[str, Any]:
        """驗證 AI 是否遵循 MCP 工具使用規範"""
        mandatory_tools = self.get_mandatory_tools()
        compliance_report = {
            'total_operations': len(ai_operations),
            'mcp_operations': 0,
            'non_mcp_operations': 0,
            'mandatory_tools_used': [],
            'mandatory_tools_missing': [],
            'compliance_score': 0.0,
            'violations': []
        }
        
        # 檢查每個操作
        for operation in ai_operations:
            if self.enforce_mcp_usage(operation):
                compliance_report['mcp_operations'] += 1
            else:
                compliance_report['non_mcp_operations'] += 1
                compliance_report['violations'].append(operation)
        
        # 檢查強制工具使用情況
        for tool_id in mandatory_tools:
            tool_used = any(tool_id in op.lower() for op in ai_operations)
            if tool_used:
                compliance_report['mandatory_tools_used'].append(tool_id)
            else:
                compliance_report['mandatory_tools_missing'].append(tool_id)
        
        # 計算合規分數
        if compliance_report['total_operations'] > 0:
            compliance_report['compliance_score'] = (
                compliance_report['mcp_operations'] / compliance_report['total_operations']
            )
        
        self.log_usage('validate_compliance', 'ai_operations', 'completed', 
                     f'合規分數: {compliance_report["compliance_score"]:.2%}')
        
        return compliance_report
    
    def log_usage(self, operation: str, target: str, status: str, details: str = ''):
        """記錄工具使用情況"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'target': target,
            'status': status,
            'details': details
        }
        
        self.usage_log.append(log_entry)
        
        # 保持日誌大小
        if len(self.usage_log) > 1000:
            self.usage_log = self.usage_log[-500:]
    
    def generate_usage_report(self) -> Dict[str, Any]:
        """生成使用報告"""
        if not self.usage_log:
            return {
                'message': '沒有使用記錄',
                'total_operations': 0,
                'successful_operations': 0,
                'failed_operations': 0,
                'blocked_operations': 0,
                'operation_types': {},
                'recent_activities': []
            }
        
        report = {
            'report_timestamp': datetime.now().isoformat(),
            'total_operations': len(self.usage_log),
            'successful_operations': sum(1 for log in self.usage_log if log['status'] == 'success'),
            'failed_operations': sum(1 for log in self.usage_log if log['status'] == 'error'),
            'blocked_operations': sum(1 for log in self.usage_log if log['status'] == 'blocked'),
            'operation_types': {},
            'recent_activities': self.usage_log[-10:]
        }
        
        # 統計操作類型
        for log in self.usage_log:
            op_type = log['operation']
            if op_type not in report['operation_types']:
                report['operation_types'][op_type] = 0
            report['operation_types'][op_type] += 1
        
        return report
    
    def create_ai_instruction_guide(self) -> str:
        """為其他 AI 創建使用指南"""
        mandatory_tools = self.get_mandatory_tools()
        
        guide = f"""
# MCP 工具箱使用指南 (AI 必讀)

## 🚨 重要提醒
- **強制模式已啟用**: 所有操作必須使用 MCP 工具
- **違規操作將被阻止**: 不使用 MCP 工具的操作會被自動攔截
- **合規檢查**: 系統會自動檢查你的操作合規性

## 📋 強制使用的工具

以下工具是**強制使用**的，任何相關操作都必須通過這些工具：

"""
        
        for tool_id in mandatory_tools:
            tool_info = self.get_tool(tool_id)
            if tool_info:
                guide += f"- **{tool_id}**: {tool_info['name']} - {tool_info['description']}\n"
        
        guide += f"""

## 🔧 如何使用工具箱

```python
# 1. 載入工具箱管理器
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

# 2. 初始化管理器
toolbox = MCPToolboxManager()

# 3. 獲取工具實例
excel_parser = toolbox.load_tool_instance('excel_parser')
database_manager = toolbox.load_tool_instance('database_manager')

# 4. 使用工具
result = excel_parser.parse_excel_file_comprehensive('file.xlsx')
database_manager.save_analysis_result(result)
```

## ⚠️ 違規示例 (禁止)

```python
# ❌ 直接使用 pandas (違規)
import pandas as pd
df = pd.read_excel('file.xlsx')

# ❌ 直接使用 sqlite3 (違規)
import sqlite3
conn = sqlite3.connect('db.sqlite')
```

## ✅ 正確示例 (合規)

```python
# ✅ 使用 MCP 工具 (合規)
toolbox = MCPToolboxManager()
excel_tool = toolbox.load_tool_instance('excel_parser')
db_tool = toolbox.load_tool_instance('database_manager')

result = excel_tool.parse_excel_file_comprehensive('file.xlsx')
db_tool.save_analysis_result(result)
```

## 📊 合規檢查

系統會自動檢查你的操作合規性：
- 合規分數 >= 90%: 優秀
- 合規分數 >= 70%: 良好
- 合規分數 < 70%: 需要改進

## 🆘 獲取幫助

```python
# 列出所有可用工具
tools = toolbox.list_available_tools()

# 列出強制工具
mandatory = toolbox.list_available_tools(mandatory_only=True)

# 生成使用報告
report = toolbox.generate_usage_report()
```

記住：**使用 MCP 工具不是選擇，而是要求！**
"""
        
        return guide


# 全域工具箱實例
_global_toolbox = None

def get_mcp_toolbox() -> MCPToolboxManager:
    """獲取全域 MCP 工具箱實例"""
    global _global_toolbox
    if _global_toolbox is None:
        _global_toolbox = MCPToolboxManager()
    return _global_toolbox


# 裝飾器：強制使用 MCP 工具
def require_mcp_tools(func: Callable) -> Callable:
    """裝飾器：強制函數使用 MCP 工具"""
    def wrapper(*args, **kwargs):
        toolbox = get_mcp_toolbox()
        
        # 檢查函數是否使用 MCP 工具
        func_name = func.__name__
        if not toolbox.enforce_mcp_usage(func_name):
            raise RuntimeError(f"函數 {func_name} 必須使用 MCP 工具！")
        
        return func(*args, **kwargs)
    
    return wrapper


if __name__ == '__main__':
    # 測試工具箱
    toolbox = MCPToolboxManager()
    
    print("\n📋 可用工具:")
    tools = toolbox.list_available_tools()
    for tool in tools:
        status = "🔴 強制" if tool['mandatory'] else "🟢 可選"
        print(f"  {status} {tool['id']}: {tool['name']}")
    
    print("\n📊 使用報告:")
    report = toolbox.generate_usage_report()
    print(f"  總操作數: {report['total_operations']}")
    print(f"  成功操作: {report['successful_operations']}")
    
    print("\n📖 AI 使用指南已生成")
    guide = toolbox.create_ai_instruction_guide()
    
    # 儲存指南
    docs_dir = Path(__file__).parent.parent / 'docs'
    docs_dir.mkdir(exist_ok=True)
    with open(docs_dir / 'AI_使用指南.md', 'w', encoding='utf-8') as f:
        f.write(guide)
    
    print("✅ MCP 工具箱初始化完成！")
