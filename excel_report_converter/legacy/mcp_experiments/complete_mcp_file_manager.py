#!/usr/bin/env python3
"""
完整的MCP檔案管理系統
管理MCP相關檔案、版本控制、備份和記憶讀取
"""

import os
import json
import shutil
import hashlib
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict

@dataclass
class MCPFile:
    """MCP檔案資訊"""
    file_id: str = ""
    file_name: str = ""
    file_path: str = ""
    file_type: str = ""  # 'tool', 'config', 'data', 'log', 'backup', 'memory', 'spec'
    project_id: str = ""
    file_size: int = 0
    file_hash: str = ""
    version: str = "1.0.0"
    created_at: str = ""
    updated_at: str = ""
    last_accessed: str = ""
    access_count: int = 0
    status: str = "active"  # 'active', 'archived', 'deleted'
    importance: str = "medium"  # 'critical', 'high', 'medium', 'low'
    metadata: Dict[str, Any] = None

class CompleteMCPFileManager:
    """完整的MCP檔案管理器"""
    
    def __init__(self, base_path: str = "MCP_Toolbox", db_path: str = "excel_reports.db"):
        self.base_path = Path(base_path)
        self.db_path = db_path
        self.data_path = self.base_path / "data"
        self.files_path = self.base_path / "files"
        self.backups_path = self.base_path / "backups"
        self.logs_path = self.base_path / "logs"
        self.memory_path = self.base_path / "memory"
        
        self.init_complete_system()
        print("🗂️ 完整MCP檔案管理系統已初始化")
    
    def init_complete_system(self):
        """初始化完整系統"""
        
        # 建立目錄結構
        directories = [
            self.base_path,
            self.data_path,
            self.files_path,
            self.backups_path,
            self.logs_path,
            self.memory_path,
            self.files_path / "tools",
            self.files_path / "configs",
            self.files_path / "templates",
            self.files_path / "outputs",
            self.files_path / "specs"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        # 初始化資料庫表
        self.init_database_tables()
        
        # 建立檔案註冊表
        self.registry_path = self.data_path / "complete_file_registry.json"
        if not self.registry_path.exists():
            self._create_initial_registry()
        
        print("  ✅ 完整MCP檔案系統已初始化")
    
    def init_database_tables(self):
        """初始化資料庫表"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # MCP檔案管理表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_file_management (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT UNIQUE NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT NOT NULL,
                project_id TEXT,
                file_size INTEGER DEFAULT 0,
                file_hash TEXT,
                version TEXT DEFAULT '1.0.0',
                importance TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'active',
                access_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_accessed DATETIME
            )
        ''')
        
        # 檔案版本歷史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_file_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT NOT NULL,
                version TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                backup_path TEXT,
                change_description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 檔案存取記錄表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mcp_file_access_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT NOT NULL,
                access_type TEXT NOT NULL,  -- 'read', 'write', 'backup', 'restore'
                user_context TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        print("  ✅ MCP檔案管理資料庫表已初始化")
    
    def _create_initial_registry(self):
        """建立初始檔案註冊表"""
        
        initial_registry = {
            "version": "2.0.0",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "files": {},
            "projects": {
                "excel_report_converter": {
                    "name": "Excel報表轉換系統",
                    "description": "監造與營造報表處理和分析系統",
                    "files": [],
                    "critical_files": []
                },
                "template_based_converter": {
                    "name": "Template-Based Converter",
                    "description": "基於範本的高效轉換系統",
                    "files": [],
                    "critical_files": []
                },
                "mcp_integration": {
                    "name": "MCP工具箱整合",
                    "description": "Model Context Protocol工具整合和管理",
                    "files": [],
                    "critical_files": []
                }
            },
            "file_types": {
                "tool": "MCP工具檔案",
                "config": "配置檔案",
                "data": "資料檔案",
                "log": "日誌檔案",
                "backup": "備份檔案",
                "template": "範本檔案",
                "output": "輸出檔案",
                "memory": "記憶檔案",
                "spec": "規格檔案"
            },
            "statistics": {
                "total_files": 0,
                "total_size": 0,
                "last_cleanup": None,
                "last_backup": None
            }
        }
        
        with open(self.registry_path, 'w', encoding='utf-8') as f:
            json.dump(initial_registry, f, ensure_ascii=False, indent=2)
        
        print("  📋 初始檔案註冊表已建立")
    
    def register_file(self, file_path: str, file_type: str, project_id: str = "", 
                     importance: str = "medium", metadata: Dict[str, Any] = None) -> str:
        """註冊檔案到MCP系統"""
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"檔案不存在: {file_path}")
        
        # 生成檔案資訊
        file_info = self._analyze_file(file_path, file_type, project_id, importance, metadata)
        
        # 儲存到資料庫
        self._save_file_to_database(file_info)
        
        # 更新註冊表
        self._update_registry(file_info)
        
        # 記錄存取
        self._log_file_access(file_info.file_id, "register", f"註冊{file_type}檔案")
        
        print(f"  📝 檔案已註冊: {file_info.file_name} (ID: {file_info.file_id})")
        return file_info.file_id
    
    def _analyze_file(self, file_path: str, file_type: str, project_id: str, 
                     importance: str, metadata: Dict[str, Any]) -> MCPFile:
        """分析檔案資訊"""
        
        file_path_obj = Path(file_path)
        
        # 計算檔案雜湊
        file_hash = self._calculate_file_hash(file_path)
        
        # 生成檔案ID
        timestamp = int(datetime.now().timestamp())
        file_id = f"{file_type}_{file_hash[:8]}_{timestamp}"
        
        # 建立檔案資訊
        file_info = MCPFile(
            file_id=file_id,
            file_name=file_path_obj.name,
            file_path=str(file_path_obj.absolute()),
            file_type=file_type,
            project_id=project_id,
            file_size=file_path_obj.stat().st_size,
            file_hash=file_hash,
            importance=importance,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        return file_info
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """計算檔案雜湊值"""
        
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _save_file_to_database(self, file_info: MCPFile):
        """儲存檔案到資料庫"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO mcp_file_management 
            (file_id, file_name, file_path, file_type, project_id, file_size, 
             file_hash, version, importance, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            file_info.file_id, file_info.file_name, file_info.file_path,
            file_info.file_type, file_info.project_id, file_info.file_size,
            file_info.file_hash, file_info.version, file_info.importance,
            file_info.status, file_info.created_at, file_info.updated_at
        ))
        
        conn.commit()
        conn.close()
    
    def _update_registry(self, file_info: MCPFile):
        """更新註冊表"""
        
        registry = self._load_registry()
        
        # 註冊檔案
        registry["files"][file_info.file_id] = asdict(file_info)
        
        # 更新專案關聯
        if file_info.project_id and file_info.project_id in registry["projects"]:
            if file_info.file_id not in registry["projects"][file_info.project_id]["files"]:
                registry["projects"][file_info.project_id]["files"].append(file_info.file_id)
            
            # 如果是關鍵檔案，加入關鍵檔案清單
            if file_info.importance in ["critical", "high"]:
                if file_info.file_id not in registry["projects"][file_info.project_id]["critical_files"]:
                    registry["projects"][file_info.project_id]["critical_files"].append(file_info.file_id)
        
        # 更新統計
        registry["statistics"]["total_files"] += 1
        registry["statistics"]["total_size"] += file_info.file_size
        registry["updated_at"] = datetime.now().isoformat()
        
        # 儲存註冊表
        self._save_registry(registry)
    
    def _load_registry(self) -> dict:
        """載入檔案註冊表"""
        
        with open(self.registry_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_registry(self, registry: dict):
        """儲存檔案註冊表"""
        
        with open(self.registry_path, 'w', encoding='utf-8') as f:
            json.dump(registry, f, ensure_ascii=False, indent=2)
    
    def _log_file_access(self, file_id: str, access_type: str, user_context: str = ""):
        """記錄檔案存取"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO mcp_file_access_log 
            (file_id, access_type, user_context)
            VALUES (?, ?, ?)
        ''', (file_id, access_type, user_context))
        
        # 更新存取計數
        cursor.execute('''
            UPDATE mcp_file_management 
            SET access_count = access_count + 1,
                last_accessed = CURRENT_TIMESTAMP
            WHERE file_id = ?
        ''', (file_id,))
        
        conn.commit()
        conn.close()
    
    def backup_critical_files(self) -> Dict[str, Any]:
        """備份關鍵檔案"""
        
        print("💾 備份關鍵檔案")
        
        registry = self._load_registry()
        backup_results = {
            "backup_time": datetime.now().isoformat(),
            "backed_up_files": [],
            "failed_backups": [],
            "total_size": 0
        }
        
        # 獲取所有關鍵檔案
        critical_files = []
        for project_id, project_info in registry["projects"].items():
            critical_files.extend(project_info.get("critical_files", []))
        
        for file_id in critical_files:
            if file_id in registry["files"]:
                file_info = registry["files"][file_id]
                
                try:
                    backup_path = self._create_file_backup(file_info)
                    backup_results["backed_up_files"].append({
                        "file_id": file_id,
                        "file_name": file_info["file_name"],
                        "backup_path": backup_path
                    })
                    backup_results["total_size"] += file_info["file_size"]
                    
                    print(f"  ✅ 已備份: {file_info['file_name']}")
                    
                except Exception as e:
                    backup_results["failed_backups"].append({
                        "file_id": file_id,
                        "file_name": file_info["file_name"],
                        "error": str(e)
                    })
                    print(f"  ❌ 備份失敗: {file_info['file_name']} - {e}")
        
        # 更新統計
        registry["statistics"]["last_backup"] = backup_results["backup_time"]
        self._save_registry(registry)
        
        print(f"  📊 備份完成: {len(backup_results['backed_up_files'])}個檔案")
        return backup_results
    
    def _create_file_backup(self, file_info: dict) -> str:
        """建立檔案備份"""
        
        source_path = file_info["file_path"]
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"原始檔案不存在: {source_path}")
        
        # 建立備份檔名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"{file_info['file_name']}_{timestamp}.backup"
        backup_path = self.backups_path / backup_name
        
        # 複製檔案
        shutil.copy2(source_path, backup_path)
        
        # 記錄版本歷史
        self._record_file_version(file_info["file_id"], file_info.get("version", "1.0.0"), 
                                file_info["file_hash"], str(backup_path), "自動備份")
        
        return str(backup_path)
    
    def _record_file_version(self, file_id: str, version: str, file_hash: str, 
                           backup_path: str, description: str):
        """記錄檔案版本"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO mcp_file_versions 
            (file_id, version, file_hash, backup_path, change_description)
            VALUES (?, ?, ?, ?, ?)
        ''', (file_id, version, file_hash, backup_path, description))
        
        conn.commit()
        conn.close()
    
    def load_memory_files(self) -> Dict[str, Any]:
        """載入記憶檔案"""
        
        print("🧠 載入記憶檔案")
        
        memory_results = {
            "load_time": datetime.now().isoformat(),
            "loaded_memories": [],
            "failed_loads": [],
            "total_memories": 0
        }
        
        # 尋找記憶相關檔案
        memory_files = [
            ("HANDOVER_MEMORY_UPDATE.md", "memory", "critical"),
            ("load_memory.py", "tool", "high"),
            ("AI_HANDOVER_CONSTITUTION.md", "config", "critical"),
            ("PROJECT_PROGRESS_LOG.md", "memory", "high")
        ]
        
        for file_path, file_type, importance in memory_files:
            if os.path.exists(file_path):
                try:
                    # 註冊記憶檔案
                    file_id = self.register_file(
                        file_path, 
                        file_type, 
                        "mcp_integration", 
                        importance,
                        {"category": "memory", "auto_loaded": True}
                    )
                    
                    # 讀取記憶內容
                    memory_content = self._read_memory_content(file_path)
                    
                    memory_results["loaded_memories"].append({
                        "file_id": file_id,
                        "file_path": file_path,
                        "file_type": file_type,
                        "importance": importance,
                        "content_size": len(memory_content),
                        "key_sections": self._extract_key_sections(memory_content)
                    })
                    
                    print(f"  🧠 已載入記憶: {file_path}")
                    
                except Exception as e:
                    memory_results["failed_loads"].append({
                        "file_path": file_path,
                        "error": str(e)
                    })
                    print(f"  ❌ 記憶載入失敗: {file_path} - {e}")
            else:
                print(f"  ⚠️ 記憶檔案不存在: {file_path}")
        
        memory_results["total_memories"] = len(memory_results["loaded_memories"])
        
        print(f"  📊 記憶載入完成: {memory_results['total_memories']}個檔案")
        return memory_results
    
    def _read_memory_content(self, file_path: str) -> str:
        """讀取記憶內容"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 記錄存取
            file_id = self._get_file_id_by_path(file_path)
            if file_id:
                self._log_file_access(file_id, "read", "記憶載入")
            
            return content
            
        except Exception as e:
            print(f"    ❌ 讀取失敗: {e}")
            return ""
    
    def _get_file_id_by_path(self, file_path: str) -> Optional[str]:
        """根據路徑獲取檔案ID"""
        
        registry = self._load_registry()
        
        for file_id, file_info in registry["files"].items():
            if file_info["file_path"] == os.path.abspath(file_path):
                return file_id
        
        return None
    
    def _extract_key_sections(self, content: str) -> List[str]:
        """提取關鍵章節"""
        
        key_sections = []
        
        # 尋找標題和重要關鍵字
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            
            # Markdown標題
            if line.startswith('#'):
                key_sections.append(line)
            
            # 重要關鍵字
            important_keywords = ['Priority', '重要', '關鍵', '決策', '完成', '任務']
            if any(keyword in line for keyword in important_keywords):
                if len(line) < 100:  # 避免太長的行
                    key_sections.append(line)
        
        return key_sections[:10]  # 限制數量
    
    def generate_complete_report(self) -> Dict[str, Any]:
        """生成完整報告"""
        
        print("📊 生成完整MCP檔案管理報告")
        
        registry = self._load_registry()
        
        # 資料庫統計
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM mcp_file_management")
        db_file_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM mcp_file_versions")
        version_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM mcp_file_access_log")
        access_count = cursor.fetchone()[0]
        
        conn.close()
        
        # 檔案類型統計
        file_type_stats = {}
        importance_stats = {}
        project_stats = {}
        
        for file_info in registry["files"].values():
            # 檔案類型
            file_type = file_info["file_type"]
            file_type_stats[file_type] = file_type_stats.get(file_type, 0) + 1
            
            # 重要性
            importance = file_info["importance"]
            importance_stats[importance] = importance_stats.get(importance, 0) + 1
            
            # 專案
            project_id = file_info.get("project_id", "unknown")
            project_stats[project_id] = project_stats.get(project_id, 0) + 1
        
        report = {
            "report_generated_at": datetime.now().isoformat(),
            "system_info": {
                "base_path": str(self.base_path),
                "registry_version": registry["version"],
                "last_updated": registry["updated_at"]
            },
            "file_statistics": {
                "total_files_registry": registry["statistics"]["total_files"],
                "total_files_database": db_file_count,
                "total_size_mb": registry["statistics"]["total_size"] / 1024 / 1024,
                "total_versions": version_count,
                "total_accesses": access_count
            },
            "distribution": {
                "by_file_type": file_type_stats,
                "by_importance": importance_stats,
                "by_project": project_stats
            },
            "projects": {
                project_id: {
                    "name": project_info["name"],
                    "total_files": len(project_info["files"]),
                    "critical_files": len(project_info["critical_files"])
                }
                for project_id, project_info in registry["projects"].items()
            },
            "maintenance": {
                "last_backup": registry["statistics"].get("last_backup"),
                "last_cleanup": registry["statistics"].get("last_cleanup")
            }
        }
        
        return report

def main():
    """主函數"""
    
    print("🚀 完整MCP檔案管理系統")
    print("=" * 50)
    print("🎯 目標: 建立完整的MCP檔案管理、版本控制和記憶載入")
    
    file_manager = CompleteMCPFileManager()
    
    # 1. 載入記憶檔案
    print(f"\n{'='*20} 載入記憶檔案 {'='*20}")
    memory_results = file_manager.load_memory_files()
    
    # 2. 備份關鍵檔案
    print(f"\n{'='*20} 備份關鍵檔案 {'='*20}")
    backup_results = file_manager.backup_critical_files()
    
    # 3. 生成完整報告
    print(f"\n{'='*20} 生成完整報告 {'='*20}")
    report = file_manager.generate_complete_report()
    
    # 儲存報告
    report_path = "output/complete_mcp_file_management_report.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump({
            "memory_results": memory_results,
            "backup_results": backup_results,
            "system_report": report
        }, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n📊 完整報告已儲存: {report_path}")
    
    # 顯示摘要
    print(f"\n🎉 MCP檔案管理系統完成摘要:")
    print(f"  📁 總檔案數: {report['file_statistics']['total_files_database']}")
    print(f"  🧠 載入記憶: {memory_results['total_memories']}個")
    print(f"  💾 備份檔案: {len(backup_results['backed_up_files'])}個")
    print(f"  📊 總大小: {report['file_statistics']['total_size_mb']:.2f}MB")
    print(f"  🔄 版本記錄: {report['file_statistics']['total_versions']}個")
    print(f"  👁️ 存取記錄: {report['file_statistics']['total_accesses']}次")
    
    return file_manager

if __name__ == '__main__':
    main()