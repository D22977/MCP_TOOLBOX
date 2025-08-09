#!/usr/bin/env python3
"""
AI交接憲法執行系統
確保AI交接憲法的規範被實際執行
"""

import os
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

class AIConstitutionExecutor:
    """AI交接憲法執行器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_path = db_path
        self.constitution_path = "AI_HANDOVER_CONSTITUTION.md"
        self.init_constitution_tracking()
        print("🏛️ AI交接憲法執行系統已初始化")
    
    def init_constitution_tracking(self):
        """初始化憲法追蹤表"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 憲法執行記錄表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS constitution_execution_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_number TEXT NOT NULL,
                article_title TEXT NOT NULL,
                execution_type TEXT NOT NULL,  -- 'check', 'enforce', 'validate'
                execution_status TEXT NOT NULL,  -- 'passed', 'failed', 'warning'
                details TEXT,
                ai_session_id TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 交接檔案追蹤表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS handover_files_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_type TEXT NOT NULL,  -- 'core', 'memory', 'progress', 'tools'
                file_path TEXT NOT NULL,
                last_updated DATETIME,
                file_size INTEGER,
                file_hash TEXT,
                compliance_status TEXT DEFAULT 'unknown',  -- 'compliant', 'non_compliant', 'unknown'
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # AI會話追蹤表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_session_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                ai_name TEXT,
                start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                end_time DATETIME,
                handover_completed BOOLEAN DEFAULT FALSE,
                constitution_compliance_score REAL DEFAULT 0.0,
                required_files_created INTEGER DEFAULT 0,
                total_required_files INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        
        print("  ✅ 憲法追蹤表已初始化")
    
    def start_ai_session(self, ai_name: str = "Kiro") -> str:
        """開始AI會話追蹤"""
        
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ai_session_tracking 
            (session_id, ai_name, total_required_files)
            VALUES (?, ?, ?)
        ''', (session_id, ai_name, 4))  # 4個核心交接檔案
        
        conn.commit()
        conn.close()
        
        print(f"  📝 AI會話已開始: {session_id}")
        return session_id
    
    def check_article_compliance(self, article_number: str, session_id: str) -> Dict[str, Any]:
        """檢查憲法條文遵循情況"""
        
        compliance_checks = {
            "第4條": self._check_article_4_required_files,
            "第5條": self._check_article_5_progress_tracking,
            "第6條": self._check_article_6_technical_decisions,
            "第7條": self._check_article_7_decision_logic,
            "第8條": self._check_article_8_next_steps,
            "第9條": self._check_article_9_memory_classification,
            "第10條": self._check_article_10_memory_importance,
            "第11條": self._check_article_11_code_protection
        }
        
        if article_number in compliance_checks:
            result = compliance_checks[article_number]()
            
            # 記錄檢查結果
            self._log_constitution_execution(
                article_number,
                result['title'],
                'check',
                result['status'],
                result['details'],
                session_id
            )
            
            return result
        else:
            return {
                'status': 'unknown',
                'title': f'未知條文: {article_number}',
                'details': '該條文沒有對應的檢查邏輯'
            }
    
    def _check_article_4_required_files(self) -> Dict[str, Any]:
        """檢查第4條：必要檔案清單"""
        
        required_files = [
            "AI_HANDOVER_CONSTITUTION.md",
            "HANDOVER_MEMORY.md", 
            "PROJECT_TOOLS_INVENTORY.md",
            "PROJECT_PROGRESS_LOG.md"
        ]
        
        missing_files = []
        existing_files = []
        
        for file_name in required_files:
            if os.path.exists(file_name):
                existing_files.append(file_name)
                self._track_handover_file(file_name, "core")
            else:
                missing_files.append(file_name)
        
        if not missing_files:
            status = "passed"
            details = f"所有{len(required_files)}個必要檔案都存在"
        else:
            status = "failed"
            details = f"缺少檔案: {', '.join(missing_files)}"
        
        return {
            'status': status,
            'title': '必要檔案清單檢查',
            'details': details,
            'existing_files': existing_files,
            'missing_files': missing_files
        }
    
    def _check_article_5_progress_tracking(self) -> Dict[str, Any]:
        """檢查第5條：進度追蹤"""
        
        progress_file = "PROJECT_PROGRESS_LOG.md"
        
        if not os.path.exists(progress_file):
            return {
                'status': 'failed',
                'title': '進度追蹤檢查',
                'details': '進度記錄檔案不存在'
            }
        
        # 檢查進度檔案內容
        with open(progress_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_sections = ['已完成任務', '當前任務', '關鍵洞察']
        missing_sections = []
        
        for section in required_sections:
            if section not in content:
                missing_sections.append(section)
        
        if not missing_sections:
            status = "passed"
            details = "進度記錄包含所有必要章節"
        else:
            status = "warning"
            details = f"進度記錄缺少章節: {', '.join(missing_sections)}"
        
        return {
            'status': status,
            'title': '進度追蹤檢查',
            'details': details
        }
    
    def _check_article_6_technical_decisions(self) -> Dict[str, Any]:
        """檢查第6條：技術決策記錄"""
        
        # 檢查是否有技術決策記錄
        decision_indicators = [
            "決策", "選擇", "架構", "設計", "策略", "方案"
        ]
        
        decision_files = [
            "PROJECT_PROGRESS_LOG.md",
            "SYSTEM_ARCHITECTURE_UPDATE.md",
            "REALISTIC_ARCHITECTURE_DESIGN.md"
        ]
        
        decisions_found = 0
        
        for file_path in decision_files:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                for indicator in decision_indicators:
                    if indicator in content:
                        decisions_found += 1
                        break
        
        if decisions_found >= 2:
            status = "passed"
            details = f"在{decisions_found}個檔案中找到技術決策記錄"
        else:
            status = "warning"
            details = "技術決策記錄不足"
        
        return {
            'status': status,
            'title': '技術決策記錄檢查',
            'details': details
        }
    
    def _check_article_7_decision_logic(self) -> Dict[str, Any]:
        """檢查第7條：決策邏輯記錄"""
        
        logic_indicators = [
            "為什麼", "原因", "理由", "因為", "所以", "因此"
        ]
        
        files_to_check = [
            "PROJECT_PROGRESS_LOG.md",
            "anomaly_template_strategy_analysis.py"
        ]
        
        logic_found = False
        
        for file_path in files_to_check:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                logic_count = sum(1 for indicator in logic_indicators if indicator in content)
                if logic_count >= 3:
                    logic_found = True
                    break
        
        status = "passed" if logic_found else "warning"
        details = "決策邏輯記錄充足" if logic_found else "決策邏輯記錄不足"
        
        return {
            'status': status,
            'title': '決策邏輯記錄檢查',
            'details': details
        }
    
    def _check_article_8_next_steps(self) -> Dict[str, Any]:
        """檢查第8條：下一步指導"""
        
        next_step_files = [
            ".kiro/specs/template-based-converter/tasks.md",
            "PROJECT_PROGRESS_LOG.md"
        ]
        
        next_steps_found = False
        
        for file_path in next_step_files:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if "Priority" in content or "下一步" in content or "任務" in content:
                    next_steps_found = True
                    break
        
        status = "passed" if next_steps_found else "failed"
        details = "下一步指導已提供" if next_steps_found else "缺少下一步指導"
        
        return {
            'status': status,
            'title': '下一步指導檢查',
            'details': details
        }
    
    def _check_article_9_memory_classification(self) -> Dict[str, Any]:
        """檢查第9條：記憶分類標準"""
        
        memory_files = [
            "HANDOVER_MEMORY_UPDATE.md",
            "load_memory.py"
        ]
        
        classification_found = False
        
        for file_path in memory_files:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if "記憶類型" in content or "memory_type" in content:
                    classification_found = True
                    break
        
        status = "passed" if classification_found else "warning"
        details = "記憶分類系統已建立" if classification_found else "記憶分類系統不完整"
        
        return {
            'status': status,
            'title': '記憶分類標準檢查',
            'details': details
        }
    
    def _check_article_10_memory_importance(self) -> Dict[str, Any]:
        """檢查第10條：記憶重要性等級"""
        
        importance_levels = ["critical", "high", "medium", "low", "關鍵", "高", "中", "低"]
        
        memory_files = [
            "HANDOVER_MEMORY_UPDATE.md",
            "AI_HANDOVER_CONSTITUTION.md"
        ]
        
        importance_found = False
        
        for file_path in memory_files:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if any(level in content for level in importance_levels):
                    importance_found = True
                    break
        
        status = "passed" if importance_found else "warning"
        details = "記憶重要性等級已定義" if importance_found else "記憶重要性等級不明確"
        
        return {
            'status': status,
            'title': '記憶重要性等級檢查',
            'details': details
        }
    
    def _check_article_11_code_protection(self) -> Dict[str, Any]:
        """檢查第11條：程式碼保護原則"""
        
        # 檢查是否有重複造輪子的情況
        existing_tools = []
        if os.path.exists("MCP_Toolbox/data/project_tools_registry.json"):
            with open("MCP_Toolbox/data/project_tools_registry.json", 'r', encoding='utf-8') as f:
                registry = json.load(f)
                existing_tools = [tool['name'] for tool in registry.get('tools', [])]
        
        # 檢查是否有利用現有工具的證據
        reuse_evidence = len(existing_tools) > 0
        
        status = "passed" if reuse_evidence else "warning"
        details = f"發現{len(existing_tools)}個可重複使用的工具" if reuse_evidence else "缺少工具重複使用證據"
        
        return {
            'status': status,
            'title': '程式碼保護原則檢查',
            'details': details
        }
    
    def _track_handover_file(self, file_name: str, file_type: str):
        """追蹤交接檔案"""
        
        if not os.path.exists(file_name):
            return
        
        file_path = os.path.abspath(file_name)
        file_size = os.path.getsize(file_path)
        file_hash = self._calculate_file_hash(file_path)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO handover_files_tracking 
            (file_name, file_type, file_path, last_updated, file_size, file_hash, compliance_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (file_name, file_type, file_path, datetime.now().isoformat(), 
              file_size, file_hash, 'compliant'))
        
        conn.commit()
        conn.close()
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """計算檔案雜湊值"""
        
        import hashlib
        
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _log_constitution_execution(self, article_number: str, article_title: str,
                                  execution_type: str, execution_status: str,
                                  details: str, session_id: str):
        """記錄憲法執行"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO constitution_execution_log 
            (article_number, article_title, execution_type, execution_status, details, ai_session_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (article_number, article_title, execution_type, execution_status, details, session_id))
        
        conn.commit()
        conn.close()
    
    def run_full_compliance_check(self) -> Dict[str, Any]:
        """執行完整的憲法遵循檢查"""
        
        print("🏛️ 執行完整憲法遵循檢查")
        print("=" * 50)
        
        session_id = self.start_ai_session()
        
        articles_to_check = [
            "第4條", "第5條", "第6條", "第7條", 
            "第8條", "第9條", "第10條", "第11條"
        ]
        
        results = {}
        passed_count = 0
        warning_count = 0
        failed_count = 0
        
        for article in articles_to_check:
            print(f"  🔍 檢查{article}...")
            result = self.check_article_compliance(article, session_id)
            results[article] = result
            
            if result['status'] == 'passed':
                passed_count += 1
                print(f"    ✅ {result['title']}: {result['details']}")
            elif result['status'] == 'warning':
                warning_count += 1
                print(f"    ⚠️ {result['title']}: {result['details']}")
            else:
                failed_count += 1
                print(f"    ❌ {result['title']}: {result['details']}")
        
        # 計算遵循分數
        total_checks = len(articles_to_check)
        compliance_score = (passed_count + warning_count * 0.5) / total_checks
        
        # 更新會話記錄
        self._update_session_compliance(session_id, compliance_score, passed_count)
        
        summary = {
            'session_id': session_id,
            'total_checks': total_checks,
            'passed': passed_count,
            'warnings': warning_count,
            'failed': failed_count,
            'compliance_score': compliance_score,
            'results': results
        }
        
        print(f"\n📊 憲法遵循檢查完成:")
        print(f"  ✅ 通過: {passed_count}")
        print(f"  ⚠️ 警告: {warning_count}")
        print(f"  ❌ 失敗: {failed_count}")
        print(f"  📈 遵循分數: {compliance_score:.1%}")
        
        return summary
    
    def _update_session_compliance(self, session_id: str, compliance_score: float, files_created: int):
        """更新會話遵循情況"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE ai_session_tracking 
            SET constitution_compliance_score = ?,
                required_files_created = ?,
                handover_completed = ?
            WHERE session_id = ?
        ''', (compliance_score, files_created, compliance_score > 0.7, session_id))
        
        conn.commit()
        conn.close()

def main():
    """主函數"""
    
    print("🚀 AI交接憲法執行系統")
    print("=" * 40)
    print("🎯 目標: 確保AI交接憲法規範被實際執行")
    
    executor = AIConstitutionExecutor()
    
    # 執行完整遵循檢查
    compliance_result = executor.run_full_compliance_check()
    
    # 生成建議
    if compliance_result['compliance_score'] < 0.8:
        print(f"\n💡 改進建議:")
        
        for article, result in compliance_result['results'].items():
            if result['status'] in ['failed', 'warning']:
                print(f"  • {article}: {result['details']}")
    else:
        print(f"\n🎉 憲法遵循情況良好！")
    
    return executor

if __name__ == '__main__':
    main()