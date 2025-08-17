#!/usr/bin/env python3
"""
範本檢測器
用於區分快照模式和範本模式的 Excel 檔案
範本：與其他資料大都相同的檔案結構
快照：因品質問題或異常而記錄的檔案狀態
"""

import sys
import os
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, Counter
import hashlib

# 添加路徑
sys.path.append('.')
sys.path.append('MCP_Toolbox')

try:
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
    from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup
except ImportError as e:
    print(f"⚠️ 導入記憶系統失敗: {e}")


class TemplateDetector:
    """範本檢測器"""
    
    def __init__(self):
        self.version = "1.0.0"
        self.name = "Template Detector"
        
        # 初始化記憶系統
        try:
            startup_system = unified_memory_startup()
            if startup_system:
                self.memory_system = startup_system.memory_system
                self.startup_system = startup_system
                print(f"🧠 記憶系統已連接")
            else:
                self.memory_system = None
                print("⚠️ 記憶系統初始化失敗，將使用本地記錄")
        except Exception as e:
            print(f"⚠️ 記憶系統連接失敗: {e}")
            self.memory_system = None
        
        # 檢測結果存儲
        self.detection_results = {
            "templates": [],
            "snapshots": [],
            "analysis": {},
            "statistics": {}
        }
        
        # 結構特徵緩存
        self.structure_cache = {}
        
        print(f"🔍 {self.name} v{self.version} 已初始化")
    
    def calculate_file_structure_hash(self, file_path: str) -> Optional[str]:
        """計算檔案結構雜湊值"""
        try:
            # 讀取 Excel 檔案
            excel_file = pd.ExcelFile(file_path)
            
            # 提取結構特徵
            structure_features = {
                "sheet_names": sorted(excel_file.sheet_names),
                "sheet_count": len(excel_file.sheet_names)
            }
            
            # 分析每個工作表的結構
            sheet_structures = {}
            for sheet_name in excel_file.sheet_names:
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=10)  # 只讀前10行分析結構
                    
                    sheet_structures[sheet_name] = {
                        "columns": sorted(df.columns.tolist()) if not df.empty else [],
                        "column_count": len(df.columns),
                        "data_types": sorted([str(dtype) for dtype in df.dtypes.values]) if not df.empty else []
                    }
                except Exception as e:
                    sheet_structures[sheet_name] = {"error": str(e)}
            
            structure_features["sheets"] = sheet_structures
            
            # 計算結構雜湊
            structure_str = json.dumps(structure_features, sort_keys=True)
            structure_hash = hashlib.md5(structure_str.encode()).hexdigest()
            
            return structure_hash
            
        except Exception as e:
            print(f"⚠️ 計算檔案結構失敗 {file_path}: {str(e)}")
            return None
    
    def analyze_file_content_similarity(self, file_path: str) -> Dict[str, Any]:
        """分析檔案內容相似性"""
        try:
            excel_file = pd.ExcelFile(file_path)
            
            content_analysis = {
                "total_cells": 0,
                "non_empty_cells": 0,
                "unique_values": set(),
                "data_patterns": defaultdict(int),
                "sheet_analysis": {}
            }
            
            for sheet_name in excel_file.sheet_names:
                try:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    
                    if df.empty:
                        continue
                    
                    # 統計儲存格
                    total_cells = df.size
                    non_empty_cells = df.count().sum()
                    
                    content_analysis["total_cells"] += total_cells
                    content_analysis["non_empty_cells"] += non_empty_cells
                    
                    # 收集唯一值 (限制數量避免記憶體問題)
                    for col in df.columns:
                        unique_vals = df[col].dropna().unique()
                        if len(unique_vals) <= 100:  # 限制唯一值數量
                            content_analysis["unique_values"].update([str(val) for val in unique_vals])
                    
                    # 分析數據模式
                    for col in df.columns:
                        if df[col].dtype == 'object':
                            content_analysis["data_patterns"]["text_columns"] += 1
                        elif df[col].dtype in ['int64', 'float64']:
                            content_analysis["data_patterns"]["numeric_columns"] += 1
                        elif df[col].dtype == 'datetime64[ns]':
                            content_analysis["data_patterns"]["date_columns"] += 1
                    
                    content_analysis["sheet_analysis"][sheet_name] = {
                        "rows": len(df),
                        "columns": len(df.columns),
                        "non_empty_cells": non_empty_cells,
                        "fill_rate": non_empty_cells / total_cells if total_cells > 0 else 0
                    }
                    
                except Exception as e:
                    content_analysis["sheet_analysis"][sheet_name] = {"error": str(e)}
            
            # 轉換 set 為 list 以便 JSON 序列化
            content_analysis["unique_values"] = list(content_analysis["unique_values"])[:1000]  # 限制數量
            content_analysis["data_patterns"] = dict(content_analysis["data_patterns"])
            
            return content_analysis
            
        except Exception as e:
            print(f"⚠️ 分析檔案內容失敗 {file_path}: {str(e)}")
            return {"error": str(e)}
    
    def detect_templates_and_snapshots(self, data_directory: str) -> Dict[str, Any]:
        """檢測範本和快照檔案"""
        print(f"🔍 開始檢測範本和快照檔案...")
        print(f"📁 資料目錄: {data_directory}")
        
        data_path = Path(data_directory)
        if not data_path.exists():
            print(f"❌ 資料目錄不存在: {data_directory}")
            return {"error": "資料目錄不存在"}
        
        # 搜尋 Excel 檔案
        excel_files = []
        for pattern in ['*.xlsx', '*.xls']:
            excel_files.extend(data_path.glob(f"**/{pattern}"))
        
        if not excel_files:
            print("⚠️ 未找到 Excel 檔案")
            return {"error": "未找到 Excel 檔案"}
        
        print(f"📊 發現 {len(excel_files)} 個 Excel 檔案")
        
        # 分析檔案結構
        structure_groups = defaultdict(list)
        file_analyses = {}
        
        print("\n🔍 分析檔案結構...")
        for i, file_path in enumerate(excel_files, 1):
            print(f"📄 [{i}/{len(excel_files)}] 分析: {file_path.name}")
            
            # 計算結構雜湊
            structure_hash = self.calculate_file_structure_hash(str(file_path))
            if structure_hash:
                structure_groups[structure_hash].append(str(file_path))
            
            # 分析檔案內容
            content_analysis = self.analyze_file_content_similarity(str(file_path))
            file_analyses[str(file_path)] = {
                "structure_hash": structure_hash,
                "content_analysis": content_analysis,
                "file_size": file_path.stat().st_size,
                "modified_time": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
            }
        
        # 分類範本和快照
        templates = []
        snapshots = []
        
        print(f"\n📋 發現 {len(structure_groups)} 個不同的結構群組")
        
        for structure_hash, files in structure_groups.items():
            group_size = len(files)
            
            if group_size >= 3:  # 3個或以上相同結構的檔案視為範本
                print(f"📋 範本群組 [{structure_hash[:8]}]: {group_size} 個檔案")
                
                # 選擇代表性檔案作為範本
                representative_file = min(files, key=lambda f: file_analyses[f]["file_size"])
                
                template_info = {
                    "template_id": structure_hash,
                    "representative_file": representative_file,
                    "similar_files": files,
                    "file_count": group_size,
                    "structure_hash": structure_hash,
                    "analysis": file_analyses[representative_file]
                }
                
                templates.append(template_info)
                
                # 其他檔案標記為範本實例
                for file_path in files:
                    if file_path != representative_file:
                        file_analyses[file_path]["classification"] = "template_instance"
                        file_analyses[file_path]["template_id"] = structure_hash
                
                file_analyses[representative_file]["classification"] = "template_representative"
                
            else:  # 少於3個的視為快照或獨特檔案
                print(f"📸 快照群組 [{structure_hash[:8]}]: {group_size} 個檔案")
                
                for file_path in files:
                    snapshot_info = {
                        "file_path": file_path,
                        "structure_hash": structure_hash,
                        "analysis": file_analyses[file_path],
                        "reason": "unique_structure" if group_size == 1 else "small_group"
                    }
                    
                    snapshots.append(snapshot_info)
                    file_analyses[file_path]["classification"] = "snapshot"
        
        # 統計分析
        statistics = {
            "total_files": len(excel_files),
            "template_groups": len(templates),
            "template_files": sum(template["file_count"] for template in templates),
            "snapshot_files": len(snapshots),
            "structure_groups": len(structure_groups),
            "analysis_time": datetime.now().isoformat()
        }
        
        # 儲存結果
        self.detection_results = {
            "templates": templates,
            "snapshots": snapshots,
            "file_analyses": file_analyses,
            "statistics": statistics,
            "structure_groups": dict(structure_groups)
        }
        
        # 顯示結果摘要
        self._display_detection_summary()
        
        # 記錄到記憶系統
        if self.memory_system:
            self._record_detection_to_memory()
        
        return self.detection_results
    
    def _display_detection_summary(self):
        """顯示檢測結果摘要 - 使用MCP工具記錄"""
        stats = self.detection_results["statistics"]
        
        self._log_info("\n" + "="*60)
        self._log_info("📊 範本和快照檢測結果摘要")
        self._log_info("="*60)
        
        self._log_info(f"📁 總檔案數: {stats['total_files']}")
        self._log_info(f"📋 範本群組: {stats['template_groups']} 個")
        self._log_info(f"📄 範本檔案: {stats['template_files']} 個")
        self._log_info(f"📸 快照檔案: {stats['snapshot_files']} 個")
        self._log_info(f"🏗️ 結構群組: {stats['structure_groups']} 個")
        
        self._log_info(f"\n📋 範本群組詳情:")
        for i, template in enumerate(self.detection_results["templates"], 1):
            # 使用MCP工具獲取檔案名稱
            file_info_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'get_file_info',
                'file_path': template['representative_file']
            })
            file_name = file_info_result.get('info', {}).get('name', template['representative_file']) if file_info_result.get('success') else template['representative_file']
            
            self._log_info(f"  {i}. 群組 [{template['template_id'][:8]}]: {template['file_count']} 個檔案")
            self._log_info(f"     代表檔案: {file_name}")
        
        self._log_info(f"\n📸 快照檔案分析:")
        snapshot_reasons = Counter(snapshot["reason"] for snapshot in self.detection_results["snapshots"])
        for reason, count in snapshot_reasons.items():
            reason_name = {
                "unique_structure": "獨特結構",
                "small_group": "小群組"
            }.get(reason, reason)
            self._log_info(f"  {reason_name}: {count} 個檔案")
        
        self._log_info("="*60)
    
    def _record_detection_to_memory(self):
        """記錄檢測結果到記憶系統 - 使用MCP工具"""
        try:
            stats = self.detection_results["statistics"]
            
            # 使用MCP工具獲取時間戳
            timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_timestamp',
                'format': 'iso'
            })
            current_timestamp = timestamp_result.get('timestamp', '') if timestamp_result.get('success') else ''
            
            memory_content = f"""
範本和快照檢測完成:
- 總檔案數: {stats['total_files']}
- 範本群組: {stats['template_groups']} 個
- 範本檔案: {stats['template_files']} 個  
- 快照檔案: {stats['snapshot_files']} 個
- 結構群組: {stats['structure_groups']} 個
- 檢測時間: {stats['analysis_time']}

主要發現:
- 範本模式: 相同結構的檔案群組，通常表示標準化格式
- 快照模式: 獨特或異常的檔案結構，可能因品質問題產生
"""
            
            # 使用MCP記憶系統工具
            memory_result = self.mcp_registry.call_tool('memory_system', {
                'operation': 'store_processing_result',
                'content': memory_content,
                'metadata': {
                    'type': 'template_detection',
                    'total_files': stats['total_files'],
                    'template_groups': stats['template_groups'],
                    'snapshot_files': stats['snapshot_files'],
                    'timestamp': current_timestamp
                }
            })
            
            if memory_result.get('success'):
                self._log_info("✅ 檢測結果已記錄到記憶系統")
            else:
                self._log_error(f"⚠️ 記錄到記憶系統失敗: {memory_result.get('error', '未知錯誤')}")
            
        except Exception as e:
            self._log_error(f"⚠️ 記錄到記憶系統失敗: {str(e)}")
    
    def export_detection_results(self, output_path: str = None) -> str:
        """匯出檢測結果 - 使用MCP工具"""
        if not output_path:
            # 使用MCP工具獲取時間戳
            timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
                'operation': 'get_current_timestamp',
                'format': 'filename'
            })
            timestamp_str = timestamp_result.get('timestamp', 'unknown') if timestamp_result.get('success') else 'unknown'
            output_path = f"template_detection_results_{timestamp_str}.json"
        
        try:
            # 使用MCP工具序列化JSON
            json_result = self.mcp_registry.call_tool('json_operations', {
                'operation': 'serialize',
                'data': self.detection_results,
                'format': 'pretty'
            })
            
            if not json_result.get('success'):
                self._log_error(f"❌ JSON序列化失敗: {json_result.get('error', '未知錯誤')}")
                return None
            
            # 使用MCP工具寫入檔案
            write_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'write_text',
                'file_path': output_path,
                'content': json_result.get('json_string', ''),
                'encoding': 'utf-8'
            })
            
            if write_result.get('success'):
                self._log_info(f"📄 檢測結果已匯出: {output_path}")
                return output_path
            else:
                self._log_error(f"❌ 匯出檢測結果失敗: {write_result.get('error', '未知錯誤')}")
                return None
            
        except Exception as e:
            self._log_error(f"❌ 匯出檢測結果失敗: {str(e)}")
            return None
    
    def generate_template_report(self) -> str:
        """生成範本分析報告 - 使用MCP工具"""
        if not self.detection_results["templates"]:
            return "沒有檢測到範本檔案"
        
        # 使用MCP工具獲取時間戳
        timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
            'operation': 'get_current_timestamp',
            'format': 'iso'
        })
        current_time = timestamp_result.get('timestamp', '') if timestamp_result.get('success') else ''
        
        report = []
        report.append("# 範本分析報告\n")
        report.append(f"**生成時間**: {current_time}\n")
        report.append(f"**檢測器版本**: {self.version}\n\n")
        
        stats = self.detection_results["statistics"]
        report.append("## 📊 統計摘要\n")
        report.append(f"- 總檔案數: {stats['total_files']}\n")
        report.append(f"- 範本群組: {stats['template_groups']} 個\n")
        report.append(f"- 範本檔案: {stats['template_files']} 個\n")
        report.append(f"- 快照檔案: {stats['snapshot_files']} 個\n\n")
        
        report.append("## 📋 範本群組詳情\n")
        for i, template in enumerate(self.detection_results["templates"], 1):
            report.append(f"### 範本群組 {i}: {template['template_id'][:8]}\n")
            report.append(f"- **檔案數量**: {template['file_count']}\n")
            report.append(f"- **代表檔案**: {Path(template['representative_file']).name}\n")
            report.append(f"- **結構雜湊**: {template['structure_hash']}\n")
            
            # 分析代表檔案的內容
            analysis = template['analysis']['content_analysis']
            if 'error' not in analysis:
                report.append(f"- **總儲存格數**: {analysis['total_cells']}\n")
                report.append(f"- **非空儲存格**: {analysis['non_empty_cells']}\n")
                report.append(f"- **填充率**: {analysis['non_empty_cells']/analysis['total_cells']*100:.1f}%\n")
            
            report.append(f"- **相似檔案**:\n")
            for file_path in template['similar_files']:
                # 使用MCP工具獲取檔案名稱
                file_info_result = self.mcp_registry.call_tool('file_operations', {
                    'operation': 'get_file_info',
                    'file_path': file_path
                })
                file_name = file_info_result.get('info', {}).get('name', file_path) if file_info_result.get('success') else file_path
                report.append(f"  - {file_name}\n")
            report.append("\n")
        
        report.append("## 📸 快照檔案分析\n")
        snapshot_reasons = Counter(snapshot["reason"] for snapshot in self.detection_results["snapshots"])
        for reason, count in snapshot_reasons.items():
            reason_name = {
                "unique_structure": "獨特結構",
                "small_group": "小群組"
            }.get(reason, reason)
            report.append(f"- {reason_name}: {count} 個檔案\n")
        
        report_content = "".join(report)
        
        # 儲存報告 - 使用MCP工具
        timestamp_result = self.mcp_registry.call_tool('datetime_utils', {
            'operation': 'get_current_timestamp',
            'format': 'filename'
        })
        timestamp_str = timestamp_result.get('timestamp', 'unknown') if timestamp_result.get('success') else 'unknown'
        report_path = f"template_analysis_report_{timestamp_str}.md"
        
        try:
            write_result = self.mcp_registry.call_tool('file_operations', {
                'operation': 'write_text',
                'file_path': report_path,
                'content': report_content,
                'encoding': 'utf-8'
            })
            
            if write_result.get('success'):
                self._log_info(f"📄 範本分析報告已生成: {report_path}")
            else:
                self._log_error(f"⚠️ 儲存報告失敗: {write_result.get('error', '未知錯誤')}")
        except Exception as e:
            self._log_error(f"⚠️ 儲存報告失敗: {str(e)}")
        
        return report_content


def main():
    """主函數 - 使用MCP工具"""
    # 初始化檢測器
    detector = TemplateDetector()
    
    detector._log_info("🔍 範本檢測器啟動")
    detector._log_info("="*50)
    
    # 檢測範本和快照
    data_directory = "excel_report_converter/data"  # 預設資料目錄
    
    # 使用MCP工具獲取命令行參數（如果需要的話，這裡簡化處理）
    # 在實際使用中，可以通過其他方式傳遞參數
    
    detector._log_info(f"📁 使用資料目錄: {data_directory}")
    
    # 執行檢測
    results = detector.detect_templates_and_snapshots(data_directory)
    
    if "error" not in results:
        # 匯出結果
        output_file = detector.export_detection_results()
        
        # 生成報告
        report = detector.generate_template_report()
        
        detector._log_info(f"\n🎯 檢測完成！")
        if output_file:
            detector._log_info(f"📄 結果檔案: {output_file}")
        detector._log_info(f"📋 範本群組: {results['statistics']['template_groups']} 個")
        detector._log_info(f"📸 快照檔案: {results['statistics']['snapshot_files']} 個")
    else:
        detector._log_error(f"❌ 檢測失敗: {results['error']}")


if __name__ == '__main__':
    main()