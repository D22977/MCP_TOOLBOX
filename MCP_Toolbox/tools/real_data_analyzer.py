#!/usr/bin/env python3
"""
真實資料分析器 - Real Data Analyzer
分析真實的營造報表檔案，統計格式差異，執行快照檢查
解決當前驗證系統缺乏真實資料的問題
"""

import os
import sys
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass

# 添加路徑
sys.path.append(str(Path(__file__).parent.parent))
sys.path.append(str(Path(__file__).parent.parent.parent / "excel_report_converter" / "src"))

from systems.mcp_memory_system import get_mcp_memory_system

try:
    from input_layer.enhanced_excel_parser import EnhancedExcelParser
    from input_layer.snapshot_generator import SnapshotGenerator
    from database.database_manager import DatabaseManager
except ImportError as e:
    print(f"⚠️ 導入失敗: {e}")
    EnhancedExcelParser = None
    SnapshotGenerator = None
    DatabaseManager = None


@dataclass
class RealDataStats:
    """真實資料統計"""
    total_files: int
    processed_files: int
    failed_files: int
    total_cells: int
    unique_formats: int
    format_differences: List[Dict[str, Any]]
    snapshot_count: int
    processing_time: float


class RealDataAnalyzer:
    """真實資料分析器"""
    
    def __init__(self):
        self.analyzer_name = "RealDataAnalyzer"
        self.version = "1.0.0"
        
        # 初始化 MCP 組件
        self.memory_system = get_mcp_memory_system()
        
        # 初始化解析組件
        self.parser = EnhancedExcelParser() if EnhancedExcelParser else None
        self.snapshot_gen = SnapshotGenerator(None) if SnapshotGenerator else None
        self.db_manager = DatabaseManager() if DatabaseManager else None
        
        # 分析配置
        self.analysis_config = {
            'supported_extensions': ['.xlsx', '.xls'],
            'max_file_size': 50 * 1024 * 1024,  # 50MB
            'sample_directories': [
                'excel_report_converter/data',
                'excel_report_converter/temp_files',
                'MCP_Toolbox/excel_report_converter/validation/test_data'
            ],
            'format_similarity_threshold': 0.8
        }
        
        print(f"🔧 {self.analyzer_name} v{self.version} 已初始化")
        print(f"📊 支援格式: {self.analysis_config['supported_extensions']}")
    
    def discover_real_data_files(self) -> List[str]:
        """發現真實的資料檔案"""
        print("🔍 開始搜尋真實資料檔案...")
        
        discovered_files = []
        
        # 搜尋指定目錄
        for directory in self.analysis_config['sample_directories']:
            dir_path = Path(directory)
            if dir_path.exists():
                print(f"📁 搜尋目錄: {directory}")
                
                for ext in self.analysis_config['supported_extensions']:
                    pattern = f"**/*{ext}"
                    files = list(dir_path.glob(pattern))
                    
                    for file_path in files:
                        if file_path.is_file():
                            file_size = file_path.stat().st_size
                            if file_size <= self.analysis_config['max_file_size']:
                                discovered_files.append(str(file_path))
                                print(f"   ✅ 發現: {file_path.name} ({file_size:,} bytes)")
                            else:
                                print(f"   ⚠️ 檔案過大: {file_path.name} ({file_size:,} bytes)")
            else:
                print(f"❌ 目錄不存在: {directory}")
        
        # 搜尋當前目錄的 Excel 檔案
        current_dir = Path('.')
        for ext in self.analysis_config['supported_extensions']:
            pattern = f"*{ext}"
            files = list(current_dir.glob(pattern))
            
            for file_path in files:
                if file_path.is_file() and str(file_path) not in discovered_files:
                    file_size = file_path.stat().st_size
                    if file_size <= self.analysis_config['max_file_size']:
                        discovered_files.append(str(file_path))
                        print(f"   ✅ 當前目錄發現: {file_path.name} ({file_size:,} bytes)")
        
        print(f"🎯 總共發現 {len(discovered_files)} 個檔案")
        return discovered_files
    
    def analyze_real_data_files(self, file_paths: List[str]) -> RealDataStats:
        """分析真實資料檔案"""
        print(f"\n🔍 開始分析 {len(file_paths)} 個真實檔案...")
        print("=" * 60)
        
        start_time = datetime.now()
        stats = RealDataStats(
            total_files=len(file_paths),
            processed_files=0,
            failed_files=0,
            total_cells=0,
            unique_formats=0,
            format_differences=[],
            snapshot_count=0,
            processing_time=0.0
        )
        
        format_signatures = set()
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"\n📄 [{i}/{len(file_paths)}] 分析檔案: {os.path.basename(file_path)}")
            
            try:
                # 1. 解析檔案
                if not self.parser:
                    print("❌ 解析器未初始化")
                    stats.failed_files += 1
                    continue
                
                analysis_result = self.parser.parse_excel_file_comprehensive(file_path)
                
                if not analysis_result:
                    print("❌ 解析失敗")
                    stats.failed_files += 1
                    continue
                
                print(f"✅ 解析成功")
                print(f"   報表類型: {analysis_result.get('report_type', 'unknown')}")
                print(f"   工作表數: {len(analysis_result.get('sheets_analysis', []))}")
                print(f"   品質分數: {analysis_result.get('quality_score', 0):.1f}")
                
                # 2. 統計儲存格數
                file_cells = 0
                for sheet in analysis_result.get('sheets_analysis', []):
                    cell_data = sheet.get('cell_data', {})
                    file_cells += len(cell_data)
                
                stats.total_cells += file_cells
                print(f"   儲存格數: {file_cells}")
                
                # 3. 生成格式簽名
                format_signature = self._generate_format_signature(analysis_result)
                format_signatures.add(format_signature)
                
                # 4. 檢查格式差異
                format_diff = self._check_format_differences(analysis_result)
                if format_diff:
                    stats.format_differences.append({
                        'file': os.path.basename(file_path),
                        'differences': format_diff,
                        'signature': format_signature
                    })
                    print(f"   格式差異: {len(format_diff)} 個")
                
                # 5. 生成快照（如果需要）
                if self._should_create_snapshot(analysis_result):
                    snapshot_result = self._create_format_snapshot(file_path, analysis_result)
                    if snapshot_result:
                        stats.snapshot_count += 1
                        print(f"   📸 快照已生成")
                
                # 6. 儲存到資料庫（如果可用）
                if self.db_manager:
                    try:
                        record_id = self.db_manager.save_analysis_result(analysis_result)
                        print(f"   💾 已存入資料庫 (ID: {record_id})")
                    except Exception as e:
                        print(f"   ⚠️ 資料庫存入失敗: {str(e)}")
                
                stats.processed_files += 1
                
            except Exception as e:
                print(f"❌ 處理失敗: {str(e)}")
                stats.failed_files += 1
        
        # 計算統計資料
        stats.unique_formats = len(format_signatures)
        stats.processing_time = (datetime.now() - start_time).total_seconds()
        
        return stats
    
    def _generate_format_signature(self, analysis_result: Dict[str, Any]) -> str:
        """生成格式簽名"""
        signature_parts = []
        
        # 報表類型
        signature_parts.append(f"type:{analysis_result.get('report_type', 'unknown')}")
        
        # 工作表結構
        sheets = analysis_result.get('sheets_analysis', [])
        signature_parts.append(f"sheets:{len(sheets)}")
        
        # 關鍵欄位
        key_data = analysis_result.get('key_data', {})
        key_fields = sorted(key_data.keys())
        signature_parts.append(f"keys:{','.join(key_fields)}")
        
        # 儲存格數量範圍
        total_cells = sum(len(sheet.get('cell_data', {})) for sheet in sheets)
        cell_range = "small" if total_cells < 50 else "medium" if total_cells < 200 else "large"
        signature_parts.append(f"size:{cell_range}")
        
        return "|".join(signature_parts)
    
    def _check_format_differences(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """檢查格式差異"""
        differences = []
        
        # 檢查是否有標準欄位
        key_data = analysis_result.get('key_data', {})
        standard_fields = ['fill_date', 'project_name', 'responsible_person', 'actual_cost']
        
        for field in standard_fields:
            if field not in key_data:
                differences.append({
                    'type': 'missing_standard_field',
                    'field': field,
                    'severity': 'high'
                })
        
        # 檢查工作表結構
        sheets = analysis_result.get('sheets_analysis', [])
        if len(sheets) == 0:
            differences.append({
                'type': 'no_sheets',
                'severity': 'critical'
            })
        elif len(sheets) > 5:
            differences.append({
                'type': 'too_many_sheets',
                'count': len(sheets),
                'severity': 'medium'
            })
        
        # 檢查品質分數
        quality_score = analysis_result.get('quality_score', 0)
        if quality_score < 70:
            differences.append({
                'type': 'low_quality',
                'score': quality_score,
                'severity': 'high'
            })
        
        return differences
    
    def _should_create_snapshot(self, analysis_result: Dict[str, Any]) -> bool:
        """判斷是否應該創建快照"""
        # 如果品質分數低於 80 分，創建快照
        quality_score = analysis_result.get('quality_score', 0)
        if quality_score < 80:
            return True
        
        # 如果報表類型未知，創建快照
        report_type = analysis_result.get('report_type', '')
        if report_type == 'unknown' or not report_type:
            return True
        
        # 如果缺少關鍵欄位，創建快照
        key_data = analysis_result.get('key_data', {})
        if len(key_data) < 3:
            return True
        
        return False
    
    def _create_format_snapshot(self, file_path: str, analysis_result: Dict[str, Any]) -> Optional[str]:
        """創建格式快照"""
        try:
            if not self.snapshot_gen:
                return None
            
            snapshot = self.snapshot_gen.generate_snapshot(analysis_result)
            if snapshot:
                snapshot_path = self.snapshot_gen.save_snapshot(snapshot)
                return snapshot_path
            
        except Exception as e:
            print(f"⚠️ 快照生成失敗: {str(e)}")
        
        return None
    
    def generate_analysis_report(self, stats: RealDataStats, file_paths: List[str]) -> Dict[str, Any]:
        """生成分析報告"""
        report = {
            'analysis_info': {
                'analyzer': self.analyzer_name,
                'version': self.version,
                'analyzed_at': datetime.now().isoformat(),
                'total_processing_time': stats.processing_time
            },
            'file_statistics': {
                'total_files_discovered': len(file_paths),
                'total_files_analyzed': stats.total_files,
                'successfully_processed': stats.processed_files,
                'failed_processing': stats.failed_files,
                'success_rate': (stats.processed_files / stats.total_files * 100) if stats.total_files > 0 else 0
            },
            'data_statistics': {
                'total_cells_processed': stats.total_cells,
                'average_cells_per_file': stats.total_cells / stats.processed_files if stats.processed_files > 0 else 0,
                'unique_format_signatures': stats.unique_formats,
                'format_diversity_ratio': stats.unique_formats / stats.processed_files if stats.processed_files > 0 else 0
            },
            'format_analysis': {
                'files_with_differences': len(stats.format_differences),
                'format_difference_rate': (len(stats.format_differences) / stats.processed_files * 100) if stats.processed_files > 0 else 0,
                'snapshots_created': stats.snapshot_count,
                'snapshot_creation_rate': (stats.snapshot_count / stats.processed_files * 100) if stats.processed_files > 0 else 0
            },
            'detailed_differences': stats.format_differences,
            'recommendations': self._generate_recommendations(stats)
        }
        
        return report
    
    def _generate_recommendations(self, stats: RealDataStats) -> List[str]:
        """生成建議"""
        recommendations = []
        
        if stats.processed_files == 0:
            recommendations.append("❌ 沒有成功處理任何檔案，請檢查檔案格式和解析器配置")
        
        if stats.failed_files > 0:
            failure_rate = stats.failed_files / stats.total_files * 100
            recommendations.append(f"⚠️ 有 {failure_rate:.1f}% 的檔案處理失敗，需要改進錯誤處理機制")
        
        if len(stats.format_differences) > 0:
            diff_rate = len(stats.format_differences) / stats.processed_files * 100
            recommendations.append(f"📊 有 {diff_rate:.1f}% 的檔案存在格式差異，需要加強格式標準化")
        
        if stats.unique_formats > stats.processed_files * 0.5:
            recommendations.append("🔄 格式多樣性過高，建議建立統一的範本標準")
        
        if stats.snapshot_count > 0:
            recommendations.append(f"📸 已生成 {stats.snapshot_count} 個格式快照，可用於改進解析器")
        
        return recommendations
    
    def record_analysis_to_memory(self, report: Dict[str, Any]):
        """記錄分析結果到記憶系統"""
        memory_content = f"""
🔍 真實資料分析完成報告：

【檔案統計】
- 發現檔案數: {report['file_statistics']['total_files_discovered']}
- 成功處理: {report['file_statistics']['successfully_processed']}
- 處理失敗: {report['file_statistics']['failed_processing']}
- 成功率: {report['file_statistics']['success_rate']:.1f}%

【資料統計】
- 總儲存格數: {report['data_statistics']['total_cells_processed']:,}
- 平均每檔案: {report['data_statistics']['average_cells_per_file']:.0f} 個儲存格
- 唯一格式數: {report['data_statistics']['unique_format_signatures']}
- 格式多樣性: {report['data_statistics']['format_diversity_ratio']:.2f}

【格式分析】
- 格式差異檔案: {report['format_analysis']['files_with_differences']}
- 格式差異率: {report['format_analysis']['format_difference_rate']:.1f}%
- 快照生成數: {report['format_analysis']['snapshots_created']}
- 快照生成率: {report['format_analysis']['snapshot_creation_rate']:.1f}%

【處理時間】
- 總處理時間: {report['analysis_info']['total_processing_time']:.2f} 秒
"""
        
        result = self.memory_system.add_memory(
            memory_content,
            metadata={
                'type': 'real_data_analysis',
                'analyzer': self.analyzer_name,
                'files_processed': report['file_statistics']['successfully_processed'],
                'format_difference_rate': report['format_analysis']['format_difference_rate'],
                'snapshot_count': report['format_analysis']['snapshots_created'],
                'analysis_date': report['analysis_info']['analyzed_at']
            }
        )
        
        if result.get('success'):
            print("✅ 分析結果已記錄到 MCP 記憶系統")
        else:
            print(f"❌ 記憶記錄失敗: {result.get('error')}")
    
    def run_complete_analysis(self) -> Dict[str, Any]:
        """執行完整的真實資料分析"""
        print("🚀 開始執行真實資料完整分析")
        print("=" * 80)
        
        # 1. 發現真實檔案
        file_paths = self.discover_real_data_files()
        
        if not file_paths:
            print("❌ 沒有發現任何 Excel 檔案")
            return {
                'success': False,
                'error': '沒有發現任何可分析的檔案',
                'file_count': 0
            }
        
        # 2. 分析檔案
        stats = self.analyze_real_data_files(file_paths)
        
        # 3. 生成報告
        report = self.generate_analysis_report(stats, file_paths)
        
        # 4. 顯示結果
        self._display_analysis_results(report)
        
        # 5. 記錄到記憶系統
        self.record_analysis_to_memory(report)
        
        # 6. 儲存報告
        report_path = self._save_analysis_report(report)
        
        return {
            'success': True,
            'report': report,
            'report_path': report_path,
            'files_analyzed': stats.processed_files,
            'format_differences': len(stats.format_differences),
            'snapshots_created': stats.snapshot_count
        }
    
    def _display_analysis_results(self, report: Dict[str, Any]):
        """顯示分析結果"""
        print("\n" + "=" * 80)
        print("📊 真實資料分析結果")
        print("=" * 80)
        
        file_stats = report['file_statistics']
        data_stats = report['data_statistics']
        format_stats = report['format_analysis']
        
        print(f"📁 檔案處理統計:")
        print(f"   發現檔案: {file_stats['total_files_discovered']} 個")
        print(f"   成功處理: {file_stats['successfully_processed']} 個")
        print(f"   處理失敗: {file_stats['failed_processing']} 個")
        print(f"   成功率: {file_stats['success_rate']:.1f}%")
        
        print(f"\n📊 資料統計:")
        print(f"   總儲存格數: {data_stats['total_cells_processed']:,}")
        print(f"   平均每檔案: {data_stats['average_cells_per_file']:.0f} 個儲存格")
        print(f"   唯一格式數: {data_stats['unique_format_signatures']}")
        print(f"   格式多樣性: {data_stats['format_diversity_ratio']:.2f}")
        
        print(f"\n🔍 格式分析:")
        print(f"   格式差異檔案: {format_stats['files_with_differences']} 個")
        print(f"   格式差異率: {format_stats['format_difference_rate']:.1f}%")
        print(f"   快照生成數: {format_stats['snapshots_created']} 個")
        print(f"   快照生成率: {format_stats['snapshot_creation_rate']:.1f}%")
        
        # 顯示建議
        recommendations = report['recommendations']
        if recommendations:
            print(f"\n💡 建議:")
            for rec in recommendations:
                print(f"   {rec}")
        
        print("=" * 80)
    
    def _save_analysis_report(self, report: Dict[str, Any]) -> str:
        """儲存分析報告"""
        try:
            report_dir = Path("MCP_Toolbox/excel_report_converter/validation/reports")
            report_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = report_dir / f"real_data_analysis_{timestamp}.json"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"📄 分析報告已儲存: {report_file}")
            return str(report_file)
            
        except Exception as e:
            print(f"❌ 報告儲存失敗: {str(e)}")
            return ""


def main():
    """主函數"""
    analyzer = RealDataAnalyzer()
    result = analyzer.run_complete_analysis()
    
    if result['success']:
        print(f"\n🎯 分析完成摘要:")
        print(f"   檔案分析數: {result['files_analyzed']}")
        print(f"   格式差異數: {result['format_differences']}")
        print(f"   快照生成數: {result['snapshots_created']}")
        print(f"   報告路徑: {result['report_path']}")
    else:
        print(f"\n❌ 分析失敗: {result['error']}")
    
    return result


if __name__ == '__main__':
    main()