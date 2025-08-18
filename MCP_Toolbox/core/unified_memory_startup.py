#!/usr/bin/env python3
"""
統一記憶啟動系統
整合所有記憶相關功能，提供統一的啟動介面
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# 添加路徑
sys.path.append('.')
sys.path.append('MCP_Toolbox')

try:
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
    from MCP_Toolbox.core.auto_memory_loader import AutoMemoryLoader
except ImportError as e:
    print(f"[MCP] 導入記憶系統失敗: {e}")
    sys.exit(1)


class UnifiedMemoryStartup:
    """統一記憶啟動系統"""
    
    def __init__(self):
        self.memory_system = None
        self.auto_loader = None
        self.constitution_loaded = False
        self.project_tools_registry = {}
        
    def initialize_memory_system(self) -> bool:
        """初始化記憶系統"""
        try:
            print("[MCP] 正在初始化統一記憶系統...")
            
            # 初始化記憶系統
            self.memory_system = get_mcp_memory_system()
            self.auto_loader = AutoMemoryLoader()
            
            # 載入記憶憲法
            self._load_memory_constitution()
            
            # 載入專案工具註冊表
            self._load_project_tools_registry()
            
            print("[MCP] 統一記憶系統初始化成功")
            return True
            
        except Exception as e:
            print(f"[MCP] 記憶系統初始化失敗: {str(e)}")
            return False
    
    def _load_memory_constitution(self):
        """載入記憶憲法"""
        constitution_path = Path("MCP_Toolbox/config/memory_constitution.json")
        
        if not constitution_path.exists():
            # 創建預設記憶憲法
            self._create_default_constitution(constitution_path)
        
        try:
            with open(constitution_path, 'r', encoding='utf-8') as f:
                self.constitution = json.load(f)
            
            print("[MCP] 記憶憲法已載入")
            self.constitution_loaded = True
            
            # 記錄憲法載入到記憶系統
            self.memory_system.add_memory(
                f"記憶憲法已載入，包含 {len(self.constitution.get('rules', []))} 條規則",
                metadata={
                    'type': 'system_constitution',
                    'constitution_version': self.constitution.get('version', '1.0.0'),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
        except Exception as e:
            print(f"[MCP] 載入記憶憲法失敗: {str(e)}")
            self.constitution_loaded = False
    
    def _create_default_constitution(self, constitution_path: Path):
        """創建預設記憶憲法"""
        constitution_path.parent.mkdir(parents=True, exist_ok=True)
        
        default_constitution = {
            "version": "1.0.0",
            "created": datetime.now().isoformat(),
            "title": "MCP 工具箱記憶憲法",
            "description": "規範 AI 開發過程中的記憶管理和工具使用",
            "rules": [
                {
                    "id": "2.1",
                    "title": "強制使用 MCP 工具箱",
                    "description": "開發過程中必須強制使用 MCP 工具箱進行所有操作",
                    "enforcement": "mandatory",
                    "violations": "system_warning"
                },
                {
                    "id": "2.2", 
                    "title": "工具記憶登記制",
                    "description": "創立的工具必須登記在記憶中，以專案的方式進行關聯式記憶，詳細記錄",
                    "enforcement": "mandatory",
                    "violations": "tool_registration_failure"
                },
                {
                    "id": "2.3",
                    "title": "工具重複檢查",
                    "description": "創立工具之前會先搜尋專案工具箱有沒有合適的工具",
                    "enforcement": "mandatory", 
                    "violations": "duplicate_tool_creation"
                },
                {
                    "id": "2.4",
                    "title": "記憶任務清單",
                    "description": "本記憶等於一個 task.md list，完成後與人類確認後刪除",
                    "enforcement": "mandatory",
                    "violations": "task_completion_not_confirmed"
                }
            ],
            "enforcement_mechanisms": {
                "pre_tool_creation_check": True,
                "post_tool_registration": True,
                "task_completion_verification": True,
                "memory_audit_trail": True
            },
            "project_tool_registry": {
                "enabled": True,
                "registry_path": "MCP_Toolbox/data/project_tools_registry.json",
                "auto_discovery": True
            }
        }
        
        with open(constitution_path, 'w', encoding='utf-8') as f:
            json.dump(default_constitution, f, ensure_ascii=False, indent=2)
        
        print(f"[MCP] 預設記憶憲法已創建: {constitution_path}")
    
    def _load_project_tools_registry(self):
        """載入專案工具註冊表"""
        registry_path = Path("MCP_Toolbox/data/project_tools_registry.json")
        
        if not registry_path.exists():
            self._create_default_registry(registry_path)
        
        try:
            with open(registry_path, 'r', encoding='utf-8') as f:
                self.project_tools_registry = json.load(f)
            
            print(f"[MCP] 專案工具註冊表已載入，包含 {len(self.project_tools_registry.get('tools', []))} 個工具")
            
        except Exception as e:
            print(f"[MCP] 載入專案工具註冊表失敗: {str(e)}")
            self.project_tools_registry = {"tools": [], "projects": {}}
    
    def _create_default_registry(self, registry_path: Path):
        """創建預設工具註冊表"""
        registry_path.parent.mkdir(parents=True, exist_ok=True)
        
        default_registry = {
            "version": "1.0.0",
            "created": datetime.now().isoformat(),
            "tools": [],
            "projects": {},
            "categories": [
                "excel_processing",
                "data_analysis", 
                "file_management",
                "validation",
                "reporting",
                "memory_management"
            ]
        }
        
        with open(registry_path, 'w', encoding='utf-8') as f:
            json.dump(default_registry, f, ensure_ascii=False, indent=2)
        
        print(f"[MCP] 預設工具註冊表已創建: {registry_path}")
    
    def check_existing_tools(self, tool_description: str, category: str = None) -> List[Dict[str, Any]]:
        """檢查是否存在類似工具 (憲法規則 2.3)"""
        print(f"[MCP] 檢查現有工具: {tool_description}")
        
        # 搜尋記憶中的工具記錄
        memory_results = self.memory_system.search_memories(
            f"工具 {tool_description}", 
            limit=10
        )
        
        # 搜尋工具註冊表
        registry_matches = []
        for tool in self.project_tools_registry.get('tools', []):
            if (tool_description.lower() in tool.get('description', '').lower() or
                tool_description.lower() in tool.get('name', '').lower()):
                registry_matches.append(tool)
        
        existing_tools = []
        
        # 合併結果
        for memory in memory_results:
            existing_tools.append({
                'source': 'memory',
                'content': memory['content'],
                'score': memory.get('score', 0.0),
                'metadata': memory.get('metadata', {})
            })
        
        for tool in registry_matches:
            existing_tools.append({
                'source': 'registry',
                'name': tool.get('name'),
                'description': tool.get('description'),
                'path': tool.get('path'),
                'category': tool.get('category')
            })
        
        if existing_tools:
            print(f"[MCP] 發現 {len(existing_tools)} 個可能相關的現有工具")
            for i, tool in enumerate(existing_tools[:3], 1):
                if tool['source'] == 'memory':
                    print(f"  {i}. [記憶] {tool['content'][:60]}...")
                else:
                    print(f"  {i}. [註冊表] {tool['name']}: {tool['description'][:60]}...")
        else:
            print("[MCP] 未發現類似工具，可以創建新工具")
        
        return existing_tools
    
    def register_new_tool(self, tool_info: Dict[str, Any], project_name: str) -> bool:
        """註冊新工具 (憲法規則 2.2)"""
        try:
            print(f"[MCP] 註冊新工具: {tool_info.get('name', 'Unknown')}")
            
            # 添加到工具註冊表
            tool_entry = {
                "id": f"tool_{len(self.project_tools_registry.get('tools', []))}",
                "name": tool_info.get('name'),
                "description": tool_info.get('description'),
                "path": tool_info.get('path'),
                "category": tool_info.get('category', 'general'),
                "project": project_name,
                "created": datetime.now().isoformat(),
                "status": "active",
                "metadata": tool_info.get('metadata', {})
            }
            
            self.project_tools_registry.setdefault('tools', []).append(tool_entry)
            
            # 更新專案關聯
            if project_name not in self.project_tools_registry.setdefault('projects', {}):
                self.project_tools_registry['projects'][project_name] = {
                    "tools": [],
                    "created": datetime.now().isoformat()
                }
            
            self.project_tools_registry['projects'][project_name]['tools'].append(tool_entry['id'])
            
            # 儲存註冊表
            registry_path = Path("MCP_Toolbox/data/project_tools_registry.json")
            with open(registry_path, 'w', encoding='utf-8') as f:
                json.dump(self.project_tools_registry, f, ensure_ascii=False, indent=2)
            
            # 記錄到記憶系統
            memory_content = f"""
新工具已註冊:
- 工具名稱: {tool_info.get('name')}
- 專案: {project_name}
- 類別: {tool_info.get('category', 'general')}
- 路徑: {tool_info.get('path')}
- 描述: {tool_info.get('description')}
- 註冊時間: {datetime.now().isoformat()}
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'tool_registration',
                    'tool_name': tool_info.get('name'),
                    'project': project_name,
                    'category': tool_info.get('category', 'general'),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print(f"[MCP] 工具 '{tool_info.get('name')}' 已成功註冊到專案 '{project_name}'")
            return True
            
        except Exception as e:
            print(f"[MCP] 工具註冊失敗: {str(e)}")
            return False
    
    def create_task_memory(self, task_description: str, project_name: str) -> str:
        """創建任務記憶 (憲法規則 2.4)"""
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        memory_content = f"""
任務記錄 [{task_id}]:
- 專案: {project_name}
- 任務描述: {task_description}
- 狀態: 進行中
- 創建時間: {datetime.now().isoformat()}
- 需要人類確認: 是
"""
        
        result = self.memory_system.add_memory(
            memory_content,
            metadata={
                'type': 'task_memory',
                'task_id': task_id,
                'project': project_name,
                'status': 'in_progress',
                'requires_human_confirmation': True,
                'timestamp': datetime.now().isoformat()
            }
        )
        
        print(f"[MCP] 任務記憶已創建: {task_id}")
        return task_id
    
    def complete_task_memory(self, task_id: str, completion_notes: str = "") -> bool:
        """完成任務記憶 (等待人類確認後刪除)"""
        try:
            # 搜尋任務記憶
            task_memories = self.memory_system.search_memories(f"任務記錄 [{task_id}]")
            
            if not task_memories:
                print(f"[MCP] 未找到任務記憶: {task_id}")
                return False
            
            # 更新任務狀態
            completion_content = f"""
任務完成記錄 [{task_id}]:
- 完成時間: {datetime.now().isoformat()}
- 完成說明: {completion_notes}
- 狀態: 等待人類確認刪除
"""
            
            self.memory_system.add_memory(
                completion_content,
                metadata={
                    'type': 'task_completion',
                    'task_id': task_id,
                    'status': 'awaiting_human_confirmation',
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            print(f"[MCP] 任務 {task_id} 已標記為完成，等待人類確認後刪除")
            return True
            
        except Exception as e:
            print(f"[MCP] 完成任務記憶失敗: {str(e)}")
            return False
    
    def get_startup_summary(self) -> Dict[str, Any]:
        """獲取啟動摘要"""
        stats = self.memory_system.get_memory_statistics()
        
        return {
            "memory_system": {
                "total_memories": stats.get('total_memories', 0),
                "provider": stats.get('provider', 'unknown'),
                "version": stats.get('system_info', {}).get('version', 'unknown')
            },
            "constitution": {
                "loaded": self.constitution_loaded,
                "rules_count": len(self.constitution.get('rules', [])) if self.constitution_loaded else 0
            },
            "tools_registry": {
                "total_tools": len(self.project_tools_registry.get('tools', [])),
                "projects_count": len(self.project_tools_registry.get('projects', {}))
            },
            "startup_time": datetime.now().isoformat()
        }
    
    def display_startup_info(self):
        """顯示啟動資訊"""
        summary = self.get_startup_summary()
        
        print("\n" + "="*60)
        print("MCP 工具箱統一記憶系統啟動完成")
        print("="*60)
        
        print(f"記憶系統:")
        print(f"   總記憶數: {summary['memory_system']['total_memories']}")
        print(f"   提供者: {summary['memory_system']['provider']}")
        print(f"   版本: {summary['memory_system']['version']}")
        
        print(f"\n記憶憲法:")
        print(f"   載入狀態: {'已載入' if summary['constitution']['loaded'] else '未載入'}")
        print(f"   規則數量: {summary['constitution']['rules_count']}")
        
        print(f"\n工具註冊表:")
        print(f"   註冊工具: {summary['tools_registry']['total_tools']} 個")
        print(f"   專案數量: {summary['tools_registry']['projects_count']} 個")
        
        print(f"\n啟動時間: {summary['startup_time']}")
        print("="*60)


def unified_memory_startup() -> UnifiedMemoryStartup:
    """統一記憶啟動函數"""
    startup_system = UnifiedMemoryStartup()
    
    if startup_system.initialize_memory_system():
        startup_system.display_startup_info()
        return startup_system
    else:
        print("[MCP] 統一記憶系統啟動失敗")
        return None


if __name__ == '__main__':
    # 執行統一記憶啟動
    startup_system = unified_memory_startup()
    
    if startup_system:
        print("\n系統已準備就緒，可以開始工作！")
        
        # 示範憲法規則使用
        print("\n示範憲法規則使用:")
        
        # 規則 2.3: 檢查現有工具
        existing_tools = startup_system.check_existing_tools("Excel 解析器", "excel_processing")
        
        # 規則 2.2: 註冊新工具 (如果沒有找到類似工具)
        if not existing_tools:
            tool_info = {
                "name": "示範工具",
                "description": "這是一個示範工具",
                "path": "demo/demo_tool.py",
                "category": "demo"
            }
            startup_system.register_new_tool(tool_info, "demo_project")
        
        # 規則 2.4: 創建任務記憶
        task_id = startup_system.create_task_memory("示範任務：測試統一記憶系統", "demo_project")
        
        print(f"\n✅ 示範完成，任務 ID: {task_id}")
    else:
        print("❌ 系統啟動失敗，請檢查配置")