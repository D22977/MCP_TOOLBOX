#!/usr/bin/env python3
"""
監造報表處理器
專門處理監造報表的讀取、分析和入庫
"""

import sys
import os
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import hashlib

# 添加路徑
sys.path.append('.')
sys.path.append('..')
sys.path.append('MCP_Toolbox')

try:
    from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
    from MCP_Toolbox.tools.template_detector import TemplateDetector
    from MCP_Toolbox.tools.real_data_analyzer import RealDataAnalyzer
except ImportError as e:
    print(f"⚠️ MCP_Toolbox 導入失敗: {e}")

from .database.database_manager import DatabaseManager
from .input_layer.enhanced_excel_parser import EnhancedExcelParser
from .input_layer.supervision_report_parser import SupervisionReportParser


class SupervisionReportProcessor:
    """監造報表處理器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_manager = DatabaseManager(db_path)
        self.excel_parser = EnhancedExcelParser()
        self.supervision_parser = SupervisionReportParser()  # 專業監造報表解析器
        
        # 初始化 MCP_Toolbox 工具
        try:
            self.memory_system = get_mcp_memory_system()
            self.template_detector = TemplateDetector()
            self.data_analyzer = RealDataAnalyzer()
            self.mcp_available = True
            print("🔗 MCP_Toolbox 工具已連接")
        except Exception as e:
            print(f"⚠️ MCP_Toolbox 連接失敗: {e}")
            self.mcp_available = False
        
        print(f"🏗️ 監造報表處理器已初始化")
    
    def process_supervision_directory(self, directory_path: str) -> Dict[str, Any]:
        """處理監造報表目錄"""
        print(f"📁 開始處理監造報表目錄: {directory_path}")
        
        directory = Path(directory_path)
        if not directory.exists():
            return {"error": f"目錄不存在: {directory_path}"}
        
        # 搜尋 Excel 檔案
        excel_files = []
        for pattern in ['*.xlsx', '*.xls']:
            excel_files.extend(directory.glob(f"**/{pattern}"))
        
        if not excel_files:
            return {"error": "未找到 Excel 檔案"}
        
        print(f"📊 發現 {len(excel_files)} 個監造報表檔案")
        
        results = {
            "total_files": len(excel_files),
            "processed_files": 0,
            "failed_files": 0,
            "supervision_reports": [],
            "errors": []
        }
        
        for i, file_path in enumerate(excel_files, 1):
            print(f"📄 [{i}/{len(excel_files)}] 處理: {file_path.name}")
            
            try:
                # 處理單個監造報表檔案
                result = self.process_supervision_file(str(file_path))
                
                if result.get('success'):
                    results["processed_files"] += 1
                    results["supervision_reports"].append(result)
                    
                    # 記錄到 MCP 記憶系統
                    if self.mcp_available:
                        self._record_to_memory(result)
                else:
                    results["failed_files"] += 1
                    results["errors"].append({
                        "file": file_path.name,
                        "error": result.get('error', '未知錯誤')
                    })
                    
            except Exception as e:
                print(f"❌ 處理檔案失敗 {file_path.name}: {str(e)}")
                results["failed_files"] += 1
                results["errors"].append({
                    "file": file_path.name,
                    "error": str(e)
                })
        
        print(f"\n✅ 監造報表處理完成:")
        print(f"   成功: {results['processed_files']} 個")
        print(f"   失敗: {results['failed_files']} 個")
        
        return results
    
    def process_supervision_file(self, file_path: str) -> Dict[str, Any]:
        """處理單個監造報表檔案"""
        try:
            file_path_obj = Path(file_path)
            
            # 基本檔案資訊
            file_info = {
                'filename': file_path_obj.name,
                'filepath': str(file_path_obj),
                'file_size': file_path_obj.stat().st_size,
                'file_hash': self._calculate_file_hash(file_path)
            }
            
            # 優先使用專業監造報表解析器
            supervision_result = self.supervision_parser.parse(file_path)
            
            if supervision_result.get('success'):
                # 使用專業解析器的結果
                analysis_result = {
                    'success': True,
                    'supervision_data': supervision_result['data'],
                    'parser_type': 'supervision_specialized'
                }
            else:
                # 備用：使用通用 Excel 解析器
                analysis_result = self.excel_parser.parse_excel_file_comprehensive(file_path)
                if not analysis_result.get('success'):
                    return {
                        'success': False,
                        'error': f"專業解析器失敗: {supervision_result.get('error', '未知錯誤')}, 通用解析器失敗: {analysis_result.get('error', '未知錯誤')}"
                    }
                analysis_result['parser_type'] = 'general_excel'
            
            # 提取監造報表特有資訊
            supervision_data = self._extract_supervision_data(analysis_result, file_info)
            
            # 儲存到資料庫
            supervision_id = self.db_manager.save_supervision_report(supervision_data)
            
            # 使用 MCP_Toolbox 進行範本檢測
            if self.mcp_available:
                template_info = self._detect_supervision_template(supervision_data)
                supervision_data['template_info'] = template_info
            
            return {
                'success': True,
                'supervision_id': supervision_id,
                'file_info': file_info,
                'supervision_data': supervision_data,
                'analysis_summary': {
                    'supervision_type': supervision_data.get('supervision_type'),
                    'report_date': supervision_data.get('key_data', {}).get('report_date'),
                    'supervisor_name': supervision_data.get('key_data', {}).get('supervisor_name'),
                    'quality_rating': supervision_data.get('key_data', {}).get('quality_rating')
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"處理檔案失敗: {str(e)}"
            }
    
    def analyze_date_differences(self, target_date: str) -> Dict[str, Any]:
        """分析指定日期的監造與營造報表差異"""
        print(f"🔍 分析日期 {target_date} 的報表差異")
        
        # 查找相同日期的報表
        same_date_reports = self.db_manager.find_same_date_reports(target_date)
        
        supervision_reports = same_date_reports['supervision_reports']
        construction_reports = same_date_reports['construction_reports']
        
        if not supervision_reports and not construction_reports:
            return {
                'success': False,
                'error': f'日期 {target_date} 沒有找到任何報表'
            }
        
        print(f"📊 找到監造報表: {len(supervision_reports)} 個")
        print(f"📊 找到營造報表: {len(construction_reports)} 個")
        
        # 進行差異分析
        diff_results = []
        
        for supervision_report in supervision_reports:
            for construction_report in construction_reports:
                diff_result = self._compare_reports(
                    supervision_report, 
                    construction_report, 
                    target_date
                )
                
                if diff_result:
                    # 儲存差異分析結果
                    diff_id = self.db_manager.save_diff_analysis(diff_result)
                    diff_result['diff_id'] = diff_id
                    diff_results.append(diff_result)
        
        return {
            'success': True,
            'target_date': target_date,
            'supervision_reports_count': len(supervision_reports),
            'construction_reports_count': len(construction_reports),
            'total_comparisons': len(diff_results),
            'diff_results': diff_results
        }
    
    def _extract_supervision_data(self, analysis_result: Dict[str, Any], file_info: Dict[str, Any]) -> Dict[str, Any]:
        """提取監造報表特有資料"""
        supervision_data = analysis_result.copy()
        supervision_data['file_info'] = file_info
        
        # 判斷監造報表類型
        supervision_type = self.db_manager._determine_supervision_type(file_info['filename'])
        supervision_data['supervision_type'] = supervision_type
        
        # 根據解析器類型提取關鍵資料
        if analysis_result.get('parser_type') == 'supervision_specialized':
            # 使用專業解析器的結果
            specialized_data = analysis_result.get('supervision_data', {})
            supervision_key_data = {
                'report_date': {'value': specialized_data.get('report_date')},
                'supervisor_name': {'value': specialized_data.get('supervising_unit')},
                'project_phase': {'value': None},
                'construction_progress': {'value': specialized_data.get('project_progress')},
                'quality_rating': {'value': None},
                'weather': {'value': specialized_data.get('weather')},
                'key_work_items': {'value': specialized_data.get('key_work_items', [])},
                'inspections_and_audits': {'value': specialized_data.get('inspections_and_audits', [])}
            }
        else:
            # 使用通用解析器的結果
            key_data = analysis_result.get('key_data', {})
            supervision_key_data = {
                'report_date': self._find_field_value(key_data, ['報表日期', '填表日期', '日期', 'date']),
                'supervisor_name': self._find_field_value(key_data, ['監造人員', '監造者', '負責人', 'supervisor']),
                'project_phase': self._find_field_value(key_data, ['工程階段', '施工階段', 'phase']),
                'construction_progress': self._find_field_value(key_data, ['施工進度', '完成進度', 'progress']),
                'quality_rating': self._find_field_value(key_data, ['品質評分', '品質等級', 'quality'])
            }
        
        supervision_data['key_data'] = supervision_key_data
        
        return supervision_data
    
    def _find_field_value(self, key_data: Dict[str, Any], possible_keys: List[str]) -> Optional[Dict[str, Any]]:
        """從可能的欄位名稱中找到值"""
        for key in possible_keys:
            if key in key_data:
                return key_data[key]
        return None
    
    def _compare_reports(self, supervision_report: Dict[str, Any], 
                        construction_report: Dict[str, Any], 
                        target_date: str) -> Optional[Dict[str, Any]]:
        """比較監造報表和營造報表的差異"""
        try:
            # 解析報表資料
            supervision_analysis = json.loads(supervision_report.get('analysis_result', '{}'))
            construction_analysis = json.loads(construction_report.get('analysis_result', '{}'))
            
            # 計算結構差異
            structure_changes = self._compare_structures(supervision_analysis, construction_analysis)
            
            # 計算欄位差異
            field_differences = self._compare_fields(supervision_analysis, construction_analysis)
            
            # 計算資料不一致
            data_inconsistencies = self._compare_data(supervision_analysis, construction_analysis)
            
            # 計算相似度分數
            similarity_score = self._calculate_similarity_score(
                structure_changes, field_differences, data_inconsistencies
            )
            
            # 判斷差異嚴重程度
            diff_severity = self._calculate_diff_severity(similarity_score)
            
            return {
                'target_date': target_date,
                'supervision_report_id': supervision_report['id'],
                'construction_report_id': construction_report['id'],
                'diff_type': 'comprehensive',
                'diff_severity': diff_severity,
                'similarity_score': similarity_score,
                'structure_changes': structure_changes,
                'field_differences': field_differences,
                'data_inconsistencies': data_inconsistencies,
                'diff_details': {
                    'supervision_file': supervision_report['filename'],
                    'construction_file': construction_report['filename'],
                    'comparison_time': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            print(f"⚠️ 報表比較失敗: {str(e)}")
            return None
    
    def _compare_structures(self, supervision_data: Dict, construction_data: Dict) -> Dict[str, Any]:
        """比較報表結構差異"""
        supervision_sheets = supervision_data.get('sheets_analysis', [])
        construction_sheets = construction_data.get('sheets_analysis', [])
        
        return {
            'supervision_sheet_count': len(supervision_sheets),
            'construction_sheet_count': len(construction_sheets),
            'sheet_count_diff': len(supervision_sheets) - len(construction_sheets),
            'supervision_sheet_names': [sheet.get('sheet_name') for sheet in supervision_sheets],
            'construction_sheet_names': [sheet.get('sheet_name') for sheet in construction_sheets]
        }
    
    def _compare_fields(self, supervision_data: Dict, construction_data: Dict) -> Dict[str, Any]:
        """比較欄位差異"""
        supervision_fields = set(supervision_data.get('key_data', {}).keys())
        construction_fields = set(construction_data.get('key_data', {}).keys())
        
        return {
            'supervision_only_fields': list(supervision_fields - construction_fields),
            'construction_only_fields': list(construction_fields - supervision_fields),
            'common_fields': list(supervision_fields & construction_fields),
            'field_overlap_ratio': len(supervision_fields & construction_fields) / max(len(supervision_fields | construction_fields), 1)
        }
    
    def _compare_data(self, supervision_data: Dict, construction_data: Dict) -> Dict[str, Any]:
        """比較資料內容差異"""
        supervision_key_data = supervision_data.get('key_data', {})
        construction_key_data = construction_data.get('key_data', {})
        
        inconsistencies = []
        
        # 比較共同欄位的值
        for field in set(supervision_key_data.keys()) & set(construction_key_data.keys()):
            supervision_value = supervision_key_data[field].get('value') if supervision_key_data[field] else None
            construction_value = construction_key_data[field].get('value') if construction_key_data[field] else None
            
            if supervision_value != construction_value:
                inconsistencies.append({
                    'field': field,
                    'supervision_value': supervision_value,
                    'construction_value': construction_value
                })
        
        return {
            'inconsistencies': inconsistencies,
            'inconsistency_count': len(inconsistencies)
        }
    
    def _calculate_similarity_score(self, structure_changes: Dict, 
                                   field_differences: Dict, 
                                   data_inconsistencies: Dict) -> float:
        """計算相似度分數 (0-1)"""
        # 結構相似度 (40% 權重)
        structure_score = 1.0 - abs(structure_changes.get('sheet_count_diff', 0)) * 0.1
        structure_score = max(0, min(1, structure_score))
        
        # 欄位相似度 (40% 權重)
        field_score = field_differences.get('field_overlap_ratio', 0)
        
        # 資料一致性 (20% 權重)
        inconsistency_count = data_inconsistencies.get('inconsistency_count', 0)
        data_score = max(0, 1 - inconsistency_count * 0.1)
        
        # 加權平均
        similarity_score = (structure_score * 0.4 + field_score * 0.4 + data_score * 0.2)
        
        return round(similarity_score, 4)
    
    def _calculate_diff_severity(self, similarity_score: float) -> int:
        """計算差異嚴重程度 (1-10)"""
        if similarity_score >= 0.9:
            return 1  # 極小差異
        elif similarity_score >= 0.8:
            return 2  # 小差異
        elif similarity_score >= 0.7:
            return 3  # 輕微差異
        elif similarity_score >= 0.6:
            return 4  # 中等差異
        elif similarity_score >= 0.5:
            return 5  # 明顯差異
        elif similarity_score >= 0.4:
            return 6  # 較大差異
        elif similarity_score >= 0.3:
            return 7  # 大差異
        elif similarity_score >= 0.2:
            return 8  # 嚴重差異
        elif similarity_score >= 0.1:
            return 9  # 極大差異
        else:
            return 10  # 完全不同
    
    def _detect_supervision_template(self, supervision_data: Dict[str, Any]) -> Dict[str, Any]:
        """使用 MCP_Toolbox 檢測監造報表範本"""
        if not self.mcp_available:
            return {}
        
        try:
            # 這裡可以使用 template_detector 進行範本識別
            # 暫時返回基本資訊
            return {
                'template_detected': True,
                'template_type': supervision_data.get('supervision_type', '未知'),
                'detection_time': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"⚠️ 範本檢測失敗: {str(e)}")
            return {}
    
    def _record_to_memory(self, result: Dict[str, Any]):
        """記錄處理結果到 MCP 記憶系統"""
        if not self.mcp_available:
            return
        
        try:
            memory_content = f"""
監造報表處理完成:
- 檔案: {result['file_info']['filename']}
- 類型: {result['supervision_data'].get('supervision_type', '未知')}
- 處理時間: {datetime.now().isoformat()}
- 資料庫ID: {result['supervision_id']}
"""
            
            self.memory_system.add_memory(
                memory_content,
                metadata={
                    'type': 'supervision_report_processing',
                    'filename': result['file_info']['filename'],
                    'supervision_type': result['supervision_data'].get('supervision_type'),
                    'supervision_id': result['supervision_id'],
                    'timestamp': datetime.now().isoformat()
                }
            )
        except Exception as e:
            print(f"⚠️ 記憶記錄失敗: {str(e)}")
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """計算檔案雜湊值"""
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            return file_hash
        except Exception:
            return ""


def main():
    """主函數 - 測試監造報表處理器"""
    print("🏗️ 監造報表處理器測試")
    
    processor = SupervisionReportProcessor()
    
    # 處理監造報表目錄
    supervision_dir = "file_convert/監造日周月報表"
    
    if len(sys.argv) > 1:
        supervision_dir = sys.argv[1]
    
    print(f"📁 處理目錄: {supervision_dir}")
    
    # 執行處理
    results = processor.process_supervision_directory(supervision_dir)
    
    if results.get('total_files', 0) > 0:
        print(f"\n📊 處理結果:")
        print(f"   總檔案: {results['total_files']}")
        print(f"   成功: {results['processed_files']}")
        print(f"   失敗: {results['failed_files']}")
        
        # 測試日期差異分析
        if results['processed_files'] > 0:
            print(f"\n🔍 測試日期差異分析...")
            # 這裡可以選擇一個日期進行測試
            test_date = "2023-01-01"  # 示例日期
            diff_results = processor.analyze_date_differences(test_date)
            
            if diff_results.get('success'):
                print(f"✅ 日期 {test_date} 差異分析完成")
                print(f"   比較次數: {diff_results['total_comparisons']}")
            else:
                print(f"⚠️ 日期 {test_date} 差異分析: {diff_results.get('error')}")
    else:
        print("❌ 沒有找到檔案進行處理")


if __name__ == '__main__':
    main()