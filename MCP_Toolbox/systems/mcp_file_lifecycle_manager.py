#!/usr/bin/env python3
"""
MCP 檔案生命週期管理系統
智能檔案組織和專案結構管理
"""

import os
import shutil
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import re


class MCPFileLifecycleManager:
    """MCP 檔案生命週期管理器"""
    
    def __init__(self):
        self.system_name = "MCP File Lifecycle Manager"
        self.version = "1.0.0"
        self.workspace_root = Path.cwd()
        
        # 專案類型和對應的目錄結構
        self.project_structures = {
            'excel_report_converter': {
                'base_path': 'excel_report_converter',
                'subdirs': ['src', 'tests', 'data', 'output', 'temp', 'docs'],
                'file_patterns': {
                    'parser': 'src/parsers/',
                    'converter': 'src/converters/',
                    'database': 'src/database/',
                    'test': 'tests/',
                    'demo': 'demos/',
                    'report': 'docs/reports/',
                    'config': 'config/'
                }
            },
            'mcp_toolbox': {
                'base_path': 'MCP_Toolbox',
                'subdirs': ['core', 'systems', 'tools', 'config', 'data', 'docs', 'tests'],
                'file_patterns': {
                    'manager': 'core/',
                    'system': 'systems/',
                    'tool': 'tools/',
                    'config': 'config/',
                    'data': 'data/',
                    'test': 'tests/',
                    'demo': 'demos/',
                    'doc': 'docs/'
                }
            },
            'mcp_enforcement_system': {
                'base_path': 'workspace/projects/mcp_enforcement_system',
                'subdirs': ['core', 'managers', 'validators', 'tests', 'config', 'docs'],
                'file_patterns': {
                    'manager': 'managers/',
                    'validator': 'validators/',
                    'enforcement': 'core/',
                    'test': 'tests/',
                    'config': 'config/'
                }
            },
            'mcp_webhook_system': {
                'base_path': 'workspace/projects/mcp_webhook_system',
                'subdirs': ['core', 'middleware', 'routers', 'models', 'tests', 'config'],
                'file_patterns': {
                    'middleware': 'middleware/',
                    'router': 'routers/',
                    'model': 'models/',
                    'webhook': 'core/',
                    'test': 'tests/'
                }
            }
        }
        
        print(f"[INIT] {self.system_name} v{self.version} 已啟動")
        print(f"[INFO] 工作目錄: {self.workspace_root}")
    
    def analyze_file_purpose(self, filename: str, content_preview: str = "") -> Dict[str, Any]:
        """分析檔案用途和應該放置的位置"""
        
        analysis = {
            'filename': filename,
            'file_type': self._get_file_type(filename),
            'purpose': 'unknown',
            'project': 'unknown',
            'suggested_location': None,
            'confidence': 0.0
        }
        
        # 根據檔名分析
        filename_lower = filename.lower()
        
        # 專案識別
        if 'excel' in filename_lower or 'report' in filename_lower or 'construction' in filename_lower:
            analysis['project'] = 'excel_report_converter'
        elif 'mcp' in filename_lower and ('toolbox' in filename_lower or 'manager' in filename_lower):
            analysis['project'] = 'mcp_toolbox'
        elif 'enforcement' in filename_lower or 'governance' in filename_lower:
            analysis['project'] = 'mcp_enforcement_system'
        elif 'webhook' in filename_lower or 'middleware' in filename_lower:
            analysis['project'] = 'mcp_webhook_system'
        elif 'mem0' in filename_lower or 'memory' in filename_lower:
            analysis['project'] = 'mcp_toolbox'
        
        # 用途識別
        if 'test' in filename_lower:
            analysis['purpose'] = 'test'
        elif 'demo' in filename_lower:
            analysis['purpose'] = 'demo'
        elif 'config' in filename_lower:
            analysis['purpose'] = 'config'
        elif 'manager' in filename_lower:
            analysis['purpose'] = 'manager'
        elif 'parser' in filename_lower:
            analysis['purpose'] = 'parser'
        elif 'converter' in filename_lower:
            analysis['purpose'] = 'converter'
        elif 'report' in filename_lower and filename.endswith('.md'):
            analysis['purpose'] = 'report'
        elif filename.endswith('.py'):
            if 'system' in filename_lower:
                analysis['purpose'] = 'system'
            elif 'tool' in filename_lower:
                analysis['purpose'] = 'tool'
            else:
                analysis['purpose'] = 'module'
        
        # 建議位置
        if analysis['project'] != 'unknown' and analysis['purpose'] != 'unknown':
            analysis['suggested_location'] = self._get_suggested_location(
                analysis['project'], 
                analysis['purpose'], 
                filename
            )
            analysis['confidence'] = 0.8
        elif analysis['project'] != 'unknown':
            analysis['suggested_location'] = self._get_suggested_location(
                analysis['project'], 
                'general', 
                filename
            )
            analysis['confidence'] = 0.6
        
        return analysis
    
    def _get_file_type(self, filename: str) -> str:
        """獲取檔案類型"""
        ext = Path(filename).suffix.lower()
        type_mapping = {
            '.py': 'python',
            '.md': 'markdown',
            '.json': 'json',
            '.txt': 'text',
            '.xlsx': 'excel',
            '.csv': 'csv',
            '.yaml': 'yaml',
            '.yml': 'yaml'
        }
        return type_mapping.get(ext, 'unknown')
    
    def _get_suggested_location(self, project: str, purpose: str, filename: str) -> str:
        """獲取建議的檔案位置"""
        if project not in self.project_structures:
            return f"{project}/{filename}"
        
        structure = self.project_structures[project]
        base_path = structure['base_path']
        
        # 根據用途找到對應的子目錄
        if purpose in structure['file_patterns']:
            subdir = structure['file_patterns'][purpose]
            return f"{base_path}/{subdir}{filename}"
        else:
            # 預設放在專案根目錄
            return f"{base_path}/{filename}"
    
    def organize_file(self, current_path: str, target_project: str = None, 
                     target_purpose: str = None) -> Dict[str, Any]:
        """組織檔案到正確位置"""
        
        current_file = Path(current_path)
        if not current_file.exists():
            return {
                'success': False,
                'error': f'檔案不存在: {current_path}'
            }
        
        # 分析檔案
        analysis = self.analyze_file_purpose(current_file.name)
        
        # 使用指定的專案和用途，或使用分析結果
        project = target_project or analysis['project']
        purpose = target_purpose or analysis['purpose']
        
        if project == 'unknown':
            return {
                'success': False,
                'error': '無法確定檔案所屬專案',
                'analysis': analysis
            }
        
        # 獲取目標位置
        suggested_location = self._get_suggested_location(project, purpose, current_file.name)
        target_path = self.workspace_root / suggested_location
        
        # 確保目標目錄存在
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # 移動檔案
            shutil.move(str(current_file), str(target_path))
            
            return {
                'success': True,
                'original_path': str(current_file),
                'new_path': str(target_path),
                'project': project,
                'purpose': purpose,
                'analysis': analysis
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'移動檔案失敗: {str(e)}',
                'original_path': str(current_file),
                'target_path': str(target_path)
            }
    
    def scan_misplaced_files(self, scan_directory: str = ".") -> List[Dict[str, Any]]:
        """掃描錯誤放置的檔案"""
        
        scan_path = Path(scan_directory)
        misplaced_files = []
        
        # 掃描根目錄中的檔案
        for file_path in scan_path.glob("*.py"):
            if file_path.is_file():
                analysis = self.analyze_file_purpose(file_path.name)
                
                # 如果檔案應該在專案目錄中但卻在根目錄
                if (analysis['project'] != 'unknown' and 
                    analysis['suggested_location'] and 
                    not str(file_path).startswith(analysis['project'])):
                    
                    misplaced_files.append({
                        'current_path': str(file_path),
                        'analysis': analysis,
                        'recommended_action': 'move_to_project_directory'
                    })
       
        
        # 掃描其他常見的錯誤放置檔案
        for pattern in ["demo_*.py", "test_*.py", "*_report.md", "record_*.py"]:
            for file_path in scan_path.glob(pattern):
                if file_path.is_file():
                    analysis = self.analyze_file_purpose(file_path.name)
                    if analysis['project'] != 'unknown':
                        misplaced_files.append({
                            'current_path': str(file_path),
                            'analysis': analysis,
                            'recommended_action': 'organize_by_purpose'
                        })
        
        return misplaced_files
    
    def create_project_structure(self, project_name: str) -> Dict[str, Any]:
        """為專案創建標準目錄結構"""
        
        if project_name not in self.project_structures:
            return {
                'success': False,
                'error': f'未知的專案類型: {project_name}'
            }
        
        structure = self.project_structures[project_name]
        base_path = Path(structure['base_path'])
        
        created_dirs = []
        
        try:
            # 創建基礎目錄
            base_path.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(base_path))
            
            # 創建子目錄
            for subdir in structure['subdirs']:
                dir_path = base_path / subdir
                dir_path.mkdir(parents=True, exist_ok=True)
                created_dirs.append(str(dir_path))
            
            return {
                'success': True,
                'project': project_name,
                'base_path': str(base_path),
                'created_directories': created_dirs
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'創建目錄結構失敗: {str(e)}',
                'project': project_name
            }
    
    def batch_organize_files(self, file_list: List[str]) -> Dict[str, Any]:
        """批次組織檔案"""
        
        results = {
            'total_files': len(file_list),
            'successful': 0,
            'failed': 0,
            'details': []
        }
        
        for file_path in file_list:
            result = self.organize_file(file_path)
            results['details'].append(result)
            
            if result['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1
        
        return results
    
    def generate_organization_report(self) -> Dict[str, Any]:
        """生成檔案組織報告"""
        
        # 掃描錯誤放置的檔案
        misplaced_files = self.scan_misplaced_files()
        
        # 分析專案結構完整性
        project_status = {}
        for project_name in self.project_structures:
            structure = self.project_structures[project_name]
            base_path = Path(structure['base_path'])
            
            project_status[project_name] = {
                'exists': base_path.exists(),
                'base_path': str(base_path),
                'missing_directories': []
            }
            
            if base_path.exists():
                for subdir in structure['subdirs']:
                    dir_path = base_path / subdir
                    if not dir_path.exists():
                        project_status[project_name]['missing_directories'].append(subdir)
        
        return {
            'scan_timestamp': datetime.now().isoformat(),
            'misplaced_files': misplaced_files,
            'project_status': project_status,
            'recommendations': self._generate_recommendations(misplaced_files, project_status)
        }
    
    def _generate_recommendations(self, misplaced_files: List[Dict], 
                                project_status: Dict) -> List[str]:
        """生成組織建議"""
        recommendations = []
        
        if misplaced_files:
            recommendations.append(f"發現 {len(misplaced_files)} 個錯誤放置的檔案，建議重新組織")
        
        for project, status in project_status.items():
            if not status['exists']:
                recommendations.append(f"建議創建 {project} 專案的目錄結構")
            elif status['missing_directories']:
                recommendations.append(
                    f"{project} 專案缺少目錄: {', '.join(status['missing_directories'])}"
                )
        
        if not recommendations:
            recommendations.append("檔案組織良好，無需調整")
        
        return recommendations


def main():
    """主函數 - 演示檔案管理功能"""
    
    manager = MCPFileLifecycleManager()
    
    print("\n[REPORT] 生成檔案組織報告...")
    report = manager.generate_organization_report()
    
    print(f"\n[SCAN] 掃描結果:")
    print(f"  錯誤放置檔案: {len(report['misplaced_files'])} 個")
    
    if report['misplaced_files']:
        print("\n[FILES] 錯誤放置的檔案:")
        for i, file_info in enumerate(report['misplaced_files'][:5], 1):
            print(f"  {i}. {file_info['current_path']}")
            print(f"     建議: {file_info['analysis']['suggested_location']}")
    
    print(f"\n[RECOMMEND] 建議:")
    for recommendation in report['recommendations']:
        print(f"  - {recommendation}")
    
    return report


if __name__ == '__main__':
    main()