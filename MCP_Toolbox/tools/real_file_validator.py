#!/usr/bin/env python3
"""
真實檔案驗證器 - Real File Validator
專門驗證 C:\dev\excel_report_converter\file_convert 目錄中的真實營造報表
執行完整的 資料 TO 資料庫 驗證流程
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
    from template_engine.format_comparator import FormatComparator
except ImportError as e:
    print(f"⚠️ 導入失敗: {e}")
    EnhancedExcelParser = None
    SnapshotGenerator = None
    DatabaseManager = None
    FormatComparator = None


@dataclass
class RealFileValidationResult:
    """真實檔案驗證結果"""
    file_path: str
    file_name: str
    file_size: int
    parsing_success: bool
    database_success: bool
    snapshot_created: bool
    completeness_score: float
    processing_time: float
    report_type: str
    total_cells: int
    key_fields_found: List[str]
    format_differences: List[Dict[str, Any]]
    error_messages: List[str]


class RealFileValidator:
    """真實檔案驗證器"""
    
    def __init__(self):
        self.validator_name = "RealFileValidator"
        self.version = "1.0.0"
        
        # 初始化 MCP 組件
        self.memory_system = get_mcp_memory_system()
        
        # 初始化解析組件
        self.parser = EnhancedExcelParser() if EnhancedExcelParser else None
        self.db_manager = DatabaseManager() if DatabaseManager else None
        self.snapshot_gen = SnapshotGenerator(self.db_manager) if SnapshotGenerator and self.db_manager else None
        self.format_comparator = FormatComparator(self.db_manager) if FormatComparator and self.db_manager else None
        
        # 目標目錄
        self.target_directory = Path("../excel_report_converter/file_convert")
        
        print(f"🔧 {self.validator_name} v{self.version} 已初始化")
        print(f"📁 目標目錄: {self.target_directory}")
        print(f"🔍 解析器: {'✅' if self.parser else '❌'}")
        print(f"💾 資料庫: {'✅' if self.db_manager else '❌'}")
        print(f"📸 快照器: {'✅' if self.snapshot_gen else '❌'}")
    
    def discover_real_files(self) -> List[str]:
        """發現真實的 Excel 檔案"""
        print("🔍 搜尋真實 Excel 檔案...")
        
        if not self.target_directory.exists():
            print(f"❌ 目標目錄不存在: {self.target_directory}")
            return []
        
        excel_files = []
        extensions = ['.xlsx', '.xls']
        
        # 遞歸搜尋所有 Excel 檔案
        for ext in extensions:
            pattern = f"**/*{ext}"
            files = list(self.target_directory.glob(pattern))
            
            for file_path in files:
                if file_path.is_file():
                    file_size = file_path.stat().st_size
                    excel_files.append(str(file_path))
                    print(f"   ✅ 發現: {file_path.name} ({file_size:,} bytes)")
        
        print(f"🎯 總共發現 {len(excel_files)} 個 Excel 檔案")
        return excel_files
    
    def validate_single_file(self, file_path: str) -> RealFileValidationResult:
        """驗證單個檔案的完整流程"""
        start_time = datetime.now()
        file_path_obj = Path(file_path)
        
        result = RealFileValidationResult(
            file_path=file_path,
            file_name=file_path_obj.name,
            file_size=file_path_obj.stat().st_size,
            parsing_success=False,
            database_success=False,
            snapshot_created=False,
            completeness_score=0.0,
            processing_time=0.0,
            report_type="unknown",
            total_cells=0,
            key_fields_found=[],
            format_differences=[],
            error_messages=[]
        )
        
        try:
            print(f"\n📄 驗證檔案: {result.file_name}")
            print(f"   檔案大小: {result.file_size:,} bytes")
            
            # 1. 解析檔案
            if not self.parser:
                result.error_messages.append("解析器未初始化")
                return result
            
            print("   🔄 步驟 1: 解析檔案...")
            analysis_result = self.parser.parse_excel_file_comprehensive(file_path)
            
            if not analysis_result:
                result.error_messages.append("檔案解析失敗")
                return result
            
            result.parsing_success = True
            result.report_type = analysis_result.get('report_type', 'unknown')
            result.completeness_score = analysis_result.get('quality_score', 0)
            
            # 統計儲存格數
            for sheet in analysis_result.get('sheets_analysis', []):
                result.total_cells += len(sheet.get('cell_data', {}))
            
            # 提取關鍵欄位
            key_data = analysis_result.get('key_data', {})
            result.key_fields_found = list(key_data.keys())
            
            print(f"   ✅ 解析成功")
            print(f"      報表類型: {result.report_type}")
            print(f"      品質分數: {result.completeness_score:.1f}")
            print(f"      儲存格數: {result.total_cells}")
            print(f"      關鍵欄位: {len(result.key_fields_found)} 個")
            
            # 2. 儲存到資料庫
            if self.db_manager:
                print("   🔄 步驟 2: 儲存到資料庫...")
                try:
                    record_id = self.db_manager.save_analysis_result(analysis_result)
                    if record_id:
                        result.database_success = True
                        print(f"   ✅ 資料庫儲存成功 (ID: {record_id})")
                    else:
                        result.error_messages.append("資料庫儲存失敗 - 無記錄ID")
                except Exception as e:
                    result.error_messages.append(f"資料庫儲存錯誤: {str(e)}")
            else:
                result.error_messages.append("資料庫管理器未初始化")
            
            # 3. 格式差異檢查
            print("   🔄 步驟 3: 格式差異檢查...")
            format_diffs = self._check_format_differences(analysis_result)
            result.format_differences = format_diffs
            
            if format_diffs:
                print(f"   ⚠️ 發現 {len(format_diffs)} 個格式差異")
                for diff in format_diffs[:3]:  # 只顯示前3個
                    print(f"      - {diff['type']}: {diff.get('description', 'N/A')}")
            else:
                print("   ✅ 格式檢查通過")
            
            # 4. 快照生成（如果需要）
            if self._should_create_snapshot(analysis_result, format_diffs):
                print("   🔄 步驟 4: 生成格式快照...")
                if self.snapshot_gen:
                    try:
                        snapshot = self.snapshot_gen.generate_snapshot(analysis_result)
                        if snapshot:
                            snapshot_path = self.snapshot_gen.save_snapshot(snapshot)
                            if snapshot_path:
                                result.snapshot_created = True
                                print(f"   📸 快照已生成: {Path(snapshot_path).name}")
                    except Exception as e:
                        result.error_messages.append(f"快照生成錯誤: {str(e)}")
                else:
                    result.error_messages.append("快照生成器未初始化")
            
        except Exception as e:
            result.error_messages.append(f"驗證過程錯誤: {str(e)}")
        
        finally:
            result.processing_time = (datetime.now() - start_time).total_seconds()
        
        return result
    
    def _check_format_differences(self, analysis_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """檢查格式差異"""
        differences = []
        
        # 檢查報表類型識別
        report_type = analysis_result.get('report_type', '')
        if report_type == 'unknown' or not report_type:
            differences.append({
                'type': 'unknown_report_type',
                'description': '無法識別報表類型',
                'severity': 'high'
            })
        
        # 檢查關鍵欄位
        key_data = analysis_result.get('key_data', {})
        standard_fields = ['fill_date', 'project_name', 'responsible_person']
        
        missing_fields = []
        for field in standard_fields:
            if field not in key_data:
                missing_fields.append(field)
        
        if missing_fields:
            differences.append({
                'type': 'missing_key_fields',
                'description': f'缺少關鍵欄位: {", ".join(missing_fields)}',
                'severity': 'medium',
                'missing_fields': missing_fields
            })
        
        # 檢查品質分數
        quality_score = analysis_result.get('quality_score', 0)
        if quality_score < 70:
            differences.append({
                'type': 'low_quality_score',
                'description': f'品質分數過低: {quality_score:.1f}',
                'severity': 'high',
                'score': quality_score
            })
        
        # 檢查工作表結構
        sheets = analysis_result.get('sheets_analysis', [])
        if len(sheets) == 0:
            differences.append({
                'type': 'no_sheets',
                'description': '沒有找到工作表',
                'severity': 'critical'
            })
        elif len(sheets) > 10:
            differences.append({
                'type': 'too_many_sheets',
                'description': f'工作表數量過多: {len(sheets)}',
                'severity': 'medium',
                'sheet_count': len(sheets)
            })
        
        return differences
    
    def _should_create_snapshot(self, analysis_result: Dict[str, Any], 
                               format_diffs: List[Dict[str, Any]]) -> bool:
        """判斷是否需要創建快照"""
        # 如果有格式差異，創建快照
        if format_diffs:
            return True
        
        # 如果品質分數低，創建快照
        quality_score = analysis_result.get('quality_score', 0)
        if quality_score < 80:
            return True
        
        # 如果報表類型未知，創建快照
        report_type = analysis_result.get('report_type', '')
        if report_type == 'unknown' or not report_type:
            return True
        
        return False
    
    def validate_all_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """驗證所有檔案"""
        print(f"\n🚀 開始驗證 {len(file_paths)} 個真實檔案")
        print("=" * 80)
        
        results = []
        stats = {
            'total_files': len(file_paths),
            'parsing_success': 0,
            'database_success': 0,
            'snapshots_created': 0,
            'total_cells': 0,
            'format_differences': 0,
            'processing_time': 0.0
        }
        
        start_time = datetime.now()
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"\n[{i}/{len(file_paths)}] ==================")
            
            result = self.validate_single_file(file_path)
            results.append(result)
            
            # 更新統計
            if result.parsing_success:
                stats['parsing_success'] += 1
            if result.database_success:
                stats['database_success'] += 1
            if result.snapshot_created:
                stats['snapshots_created'] += 1
            
            stats['total_cells'] += result.total_cells
            stats['format_differences'] += len(result.format_differences)
            
            # 顯示結果摘要
            status_parsing = "✅" if result.parsing_success else "❌"
            status_database = "✅" if result.database_success else "❌"
            status_snapshot = "📸" if result.snapshot_created else "⚪"
            
            print(f"   結果: {status_parsing} 解析 | {status_database} 資料庫 | {status_snapshot} 快照")
            print(f"   品質: {result.completeness_score:.1f}% | 儲存格: {result.total_cells} | 差異: {len(result.format_differences)}")
            
            if result.error_messages:
                print(f"   錯誤: {'; '.join(result.error_messages[:2])}")
        
        stats['processing_time'] = (datetime.now() - start_time).total_seconds()
        
        return {
            'results': results,
            'stats': stats,
            'validation_summary': self._generate_validation_summary(results, stats)
        }
    
    def _generate_validation_summary(self, results: List[RealFileValidationResult], 
                                   stats: Dict[str, Any]) -> Dict[str, Any]:
        """生成驗證摘要"""
        summary = {
            'overall_success_rate': (stats['database_success'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0,
            'parsing_success_rate': (stats['parsing_success'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0,
            'database_success_rate': (stats['database_success'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0,
            'snapshot_creation_rate': (stats['snapshots_created'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0,
            'average_quality_score': sum(r.completeness_score for r in results) / len(results) if results else 0,
            'average_cells_per_file': stats['total_cells'] / len(results) if results else 0,
            'total_format_differences': stats['format_differences'],
            'files_with_differences': len([r for r in results if r.format_differences]),
            'report_type_distribution': self._analyze_report_types(results),
            'recommendations': self._generate_recommendations(results, stats)
        }
        
        return summary
    
    def _analyze_report_types(self, results: List[RealFileValidationResult]) -> Dict[str, int]:
        """分析報表類型分布"""
        type_counts = {}
        for result in results:
            report_type = result.report_type
            type_counts[report_type] = type_counts.get(report_type, 0) + 1
        return type_counts
    
    def _generate_recommendations(self, results: List[RealFileValidationResult], 
                                stats: Dict[str, Any]) -> List[str]:
        """生成建議"""
        recommendations = []
        
        # 解析成功率建議
        parsing_rate = (stats['parsing_success'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0
        if parsing_rate < 90:
            recommendations.append(f"⚠️ 解析成功率僅 {parsing_rate:.1f}%，需要改進解析器對不同格式的支援")
        
        # 資料庫成功率建議
        db_rate = (stats['database_success'] / stats['total_files'] * 100) if stats['total_files'] > 0 else 0
        if db_rate < 90:
            recommendations.append(f"⚠️ 資料庫儲存成功率僅 {db_rate:.1f}%，需要檢查資料庫連接和資料格式")
        
        # 格式差異建議
        if stats['format_differences'] > 0:
            diff_rate = stats['format_differences'] / stats['total_files']
            recommendations.append(f"📊 平均每檔案有 {diff_rate:.1f} 個格式差異，建議建立標準化範本")
        
        # 快照建議
        if stats['snapshots_created'] > 0:
            recommendations.append(f"📸 已生成 {stats['snapshots_created']} 個快照，可用於分析格式差異模式")
        
        # 品質分數建議
        avg_quality = sum(r.completeness_score for r in results) / len(results) if results else 0
        if avg_quality < 80:
            recommendations.append(f"📈 平均品質分數 {avg_quality:.1f}，建議改進關鍵欄位識別算法")
        
        return recommendations
    
    def display_validation_results(self, validation_data: Dict[str, Any]):
        """顯示驗證結果"""
        results = validation_data['results']
        stats = validation_data['stats']
        summary = validation_data['validation_summary']
        
        print("\n" + "=" * 80)
        print("📊 真實檔案驗證結果報告")
        print("=" * 80)
        
        print(f"📁 檔案統計:")
        print(f"   總檔案數: {stats['total_files']}")
        print(f"   解析成功: {stats['parsing_success']} ({summary['parsing_success_rate']:.1f}%)")
        print(f"   資料庫成功: {stats['database_success']} ({summary['database_success_rate']:.1f}%)")
        print(f"   快照生成: {stats['snapshots_created']} ({summary['snapshot_creation_rate']:.1f}%)")
        
        print(f"\n📊 資料統計:")
        print(f"   總儲存格數: {stats['total_cells']:,}")
        print(f"   平均每檔案: {summary['average_cells_per_file']:.0f} 個儲存格")
        print(f"   平均品質分數: {summary['average_quality_score']:.1f}")
        print(f"   總格式差異: {summary['total_format_differences']}")
        
        print(f"\n📋 報表類型分布:")
        for report_type, count in summary['report_type_distribution'].items():
            percentage = (count / stats['total_files'] * 100) if stats['total_files'] > 0 else 0
            print(f"   {report_type}: {count} 個 ({percentage:.1f}%)")
        
        print(f"\n💡 建議:")
        for rec in summary['recommendations']:
            print(f"   {rec}")
        
        print(f"\n⏱️ 處理時間: {stats['processing_time']:.2f} 秒")
        print("=" * 80)
    
    def record_validation_to_memory(self, validation_data: Dict[str, Any]):
        """記錄驗證結果到記憶系統"""
        stats = validation_data['stats']
        summary = validation_data['validation_summary']
        
        memory_content = f"""
🔍 真實檔案驗證完成 - file_convert 目錄分析：

【檔案處理統計】
- 總檔案數: {stats['total_files']}
- 解析成功: {stats['parsing_success']} ({summary['parsing_success_rate']:.1f}%)
- 資料庫成功: {stats['database_success']} ({summary['database_success_rate']:.1f}%)
- 快照生成: {stats['snapshots_created']} ({summary['snapshot_creation_rate']:.1f}%)

【資料品質分析】
- 總儲存格數: {stats['total_cells']:,}
- 平均品質分數: {summary['average_quality_score']:.1f}
- 格式差異總數: {summary['total_format_differences']}
- 有差異檔案: {summary['files_with_differences']}

【報表類型分布】
{chr(10).join([f"- {k}: {v} 個" for k, v in summary['report_type_distribution'].items()])}

【處理效能】
- 總處理時間: {stats['processing_time']:.2f} 秒
- 平均每檔案: {stats['processing_time']/stats['total_files']:.2f} 秒

這是首次對真實營造報表檔案的完整驗證！
"""
        
        result = self.memory_system.add_memory(
            memory_content,
            metadata={
                'type': 'real_file_validation',
                'validator': self.validator_name,
                'files_processed': stats['total_files'],
                'success_rate': summary['overall_success_rate'],
                'database_success_rate': summary['database_success_rate'],
                'validation_date': datetime.now().isoformat()
            }
        )
        
        if result.get('success'):
            print("✅ 驗證結果已記錄到 MCP 記憶系統")
        else:
            print(f"❌ 記憶記錄失敗: {result.get('error')}")
    
    def run_complete_validation(self) -> Dict[str, Any]:
        """執行完整的真實檔案驗證"""
        print("🚀 開始執行真實檔案完整驗證")
        print(f"📁 目標目錄: {self.target_directory}")
        print("=" * 80)
        
        # 1. 發現檔案
        file_paths = self.discover_real_files()
        
        if not file_paths:
            return {
                'success': False,
                'error': '沒有發現任何 Excel 檔案',
                'file_count': 0
            }
        
        # 2. 驗證所有檔案
        validation_data = self.validate_all_files(file_paths)
        
        # 3. 顯示結果
        self.display_validation_results(validation_data)
        
        # 4. 記錄到記憶系統
        self.record_validation_to_memory(validation_data)
        
        return {
            'success': True,
            'validation_data': validation_data,
            'files_processed': validation_data['stats']['total_files'],
            'success_rate': validation_data['validation_summary']['overall_success_rate']
        }


def main():
    """主函數"""
    validator = RealFileValidator()
    result = validator.run_complete_validation()
    
    if result['success']:
        print(f"\n🎯 驗證完成！")
        print(f"   處理檔案: {result['files_processed']} 個")
        print(f"   成功率: {result['success_rate']:.1f}%")
    else:
        print(f"\n❌ 驗證失敗: {result['error']}")
    
    return result


if __name__ == '__main__':
    main()