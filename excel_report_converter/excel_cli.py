#!/usr/bin/env python3
"""
Excel 報表轉換器 CLI 介面
整合所有功能的命令列工具
"""

import os
import sys
import json
import click
from datetime import datetime
from typing import Dict, List, Any, Optional

# 添加專案路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from input_layer.enhanced_excel_parser import EnhancedExcelParser
from database.models import DatabaseManager


class ExcelConverterCLI:
    """Excel 轉換器 CLI 主類別"""
    
    def __init__(self):
        self.parser = EnhancedExcelParser()
        self.db_manager = DatabaseManager()
        self.session_id = f"cli_{int(datetime.now().timestamp())}"
        
    def process_file(self, filepath: str, save_to_db: bool = True, verbose: bool = False) -> Dict[str, Any]:
        """處理單個 Excel 檔案"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"檔案不存在: {filepath}")
        
        if verbose:
            click.echo(f"🔍 正在解析檔案: {os.path.basename(filepath)}")
        
        # 解析檔案
        analysis_result = self.parser.parse_excel_file_comprehensive(filepath)
        
        if verbose:
            click.echo(f"📊 解析完成:")
            click.echo(f"  報表類型: {analysis_result['report_type']}")
            click.echo(f"  工作表數量: {analysis_result['summary']['total_sheets']}")
            click.echo(f"  品質分數: {analysis_result['quality_score']:.1f}/100")
        
        # 儲存到資料庫
        if save_to_db:
            try:
                record_id = self.db_manager.save_analysis_result(analysis_result)
                if verbose:
                    click.echo(f"💾 已儲存到資料庫，記錄 ID: {record_id}")
                analysis_result['database_record_id'] = record_id
            except Exception as e:
                if verbose:
                    click.echo(f"⚠️  資料庫儲存失敗: {str(e)}")
                analysis_result['database_error'] = str(e)
        
        return analysis_result
    
    def batch_process(self, directory: str, pattern: str = "*.xlsx", save_to_db: bool = True, verbose: bool = False) -> List[Dict[str, Any]]:
        """批次處理目錄中的檔案"""
        import glob
        
        if not os.path.exists(directory):
            raise FileNotFoundError(f"目錄不存在: {directory}")
        
        # 找到符合模式的檔案
        search_pattern = os.path.join(directory, pattern)
        files = glob.glob(search_pattern)
        
        if not files:
            click.echo(f"⚠️  在 {directory} 中找不到符合 {pattern} 的檔案")
            return []
        
        if verbose:
            click.echo(f"📁 找到 {len(files)} 個檔案進行處理")
        
        results = []
        for i, filepath in enumerate(files, 1):
            if verbose:
                click.echo(f"\n[{i}/{len(files)}] 處理: {os.path.basename(filepath)}")
            
            try:
                result = self.process_file(filepath, save_to_db, verbose=False)
                result['batch_index'] = i
                results.append(result)
                
                if verbose:
                    status = "✅" if result['quality_score'] >= 70 else "⚠️"
                    click.echo(f"  {status} 完成 (品質: {result['quality_score']:.1f})")
                    
            except Exception as e:
                error_result = {
                    'filepath': filepath,
                    'batch_index': i,
                    'error': str(e),
                    'success': False
                }
                results.append(error_result)
                
                if verbose:
                    click.echo(f"  ❌ 失敗: {str(e)}")
        
        return results
    
    def query_database(self, report_type: str = None, date_from: str = None, date_to: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """查詢資料庫記錄"""
        try:
            return self.db_manager.query_reports(
                report_type=report_type,
                date_from=da    te_from,
                date_to=date_to,
                limit=limit
            )
        except Exception as e:
            raise Exception(f"資料庫查詢失敗: {str(e)}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """獲取統計資訊"""
        try:
            return self.db_manager.get_statistics()
        except Exception as e:
            raise Exception(f"統計資訊獲取失敗: {str(e)}")


# CLI 命令定義
@click.group()
@click.version_option(version='2.0.0', prog_name='Excel Report Converter')
def cli():
    """Excel 報表轉換器 - 智能解析和轉換 Excel 報表"""
    pass


@cli.command()
@click.argument('filepath', type=click.Path(exists=True))
@click.option('--no-save', is_flag=True, help='不儲存到資料庫')
@click.option('--output', '-o', type=click.Path(), help='輸出 JSON 檔案路徑')
@click.option('--verbose', '-v', is_flag=True, help='顯示詳細資訊')
def process(filepath, no_save, output, verbose):
    """處理單個 Excel 檔案"""
    try:
        converter = ExcelConverterCLI()
        
        # 處理檔案
        result = converter.process_file(filepath, save_to_db=not no_save, verbose=verbose)
        
        # 輸出結果
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False, default=str)
            click.echo(f"📄 結果已儲存到: {output}")
        
        if not verbose:
            click.echo(f"✅ 處理完成: {os.path.basename(filepath)}")
            click.echo(f"   報表類型: {result['report_type']}")
            click.echo(f"   品質分數: {result['quality_score']:.1f}/100")
            if result.get('contract_info'):
                click.echo(f"   契約版本: {result['contract_info']['version']}")
                click.echo(f"   契約金額: {result['contract_info']['amount']:,}")
        
    except Exception as e:
        click.echo(f"❌ 處理失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('directory', type=click.Path(exists=True, file_okay=False, dir_okay=True))
@click.option('--pattern', default='*.xlsx', help='檔案模式 (預設: *.xlsx)')
@click.option('--no-save', is_flag=True, help='不儲存到資料庫')
@click.option('--output', '-o', type=click.Path(), help='輸出 JSON 檔案路徑')
@click.option('--verbose', '-v', is_flag=True, help='顯示詳細資訊')
def batch(directory, pattern, no_save, output, verbose):
    """批次處理目錄中的 Excel 檔案"""
    try:
        converter = ExcelConverterCLI()
        
        # 批次處理
        results = converter.batch_process(directory, pattern, save_to_db=not no_save, verbose=verbose)
        
        if not results:
            click.echo("⚠️  沒有找到要處理的檔案")
            return
        
        # 統計結果
        successful = sum(1 for r in results if r.get('success', True) and 'error' not in r)
        failed = len(results) - successful
        avg_quality = sum(r.get('quality_score', 0) for r in results if 'quality_score' in r) / max(1, successful)
        
        # 輸出結果
        if output:
            batch_report = {
                'session_id': converter.session_id,
                'timestamp': datetime.now().isoformat(),
                'directory': directory,
                'pattern': pattern,
                'summary': {
                    'total_files': len(results),
                    'successful': successful,
                    'failed': failed,
                    'success_rate': successful / len(results),
                    'average_quality_score': avg_quality
                },
                'results': results
            }
            
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(batch_report, f, indent=2, ensure_ascii=False, default=str)
            click.echo(f"📄 批次報告已儲存到: {output}")
        
        # 顯示摘要
        click.echo(f"\n📊 批次處理完成:")
        click.echo(f"   總檔案數: {len(results)}")
        click.echo(f"   ✅ 成功: {successful}")
        click.echo(f"   ❌ 失敗: {failed}")
        click.echo(f"   📈 成功率: {successful/len(results):.1%}")
        if successful > 0:
            click.echo(f"   🏆 平均品質: {avg_quality:.1f}/100")
        
    except Exception as e:
        click.echo(f"❌ 批次處理失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--type', 'report_type', type=click.Choice(['daily', 'weekly', 'monthly']), help='報表類型')
@click.option('--from', 'date_from', help='開始日期 (YYYY-MM-DD)')
@click.option('--to', 'date_to', help='結束日期 (YYYY-MM-DD)')
@click.option('--limit', default=10, help='限制結果數量')
@click.option('--output', '-o', type=click.Path(), help='輸出 JSON 檔案路徑')
def query(report_type, date_from, date_to, limit, output):
    """查詢資料庫中的報表記錄"""
    try:
        converter = ExcelConverterCLI()
        
        # 查詢資料庫
        records = converter.query_database(report_type, date_from, date_to, limit)
        
        if not records:
            click.echo("📭 沒有找到符合條件的記錄")
            return
        
        # 輸出結果
        if output:
            query_result = {
                'timestamp': datetime.now().isoformat(),
                'query_parameters': {
                    'report_type': report_type,
                    'date_from': date_from,
                    'date_to': date_to,
                    'limit': limit
                },
                'record_count': len(records),
                'records': records
            }
            
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(query_result, f, indent=2, ensure_ascii=False, default=str)
            click.echo(f"📄 查詢結果已儲存到: {output}")
        
        # 顯示記錄
        click.echo(f"📋 找到 {len(records)} 筆記錄:")
        for i, record in enumerate(records, 1):
            click.echo(f"\n[{i}] {record.get('filename', 'Unknown')}")
            click.echo(f"    類型: {record.get('report_type', 'Unknown')}")
            click.echo(f"    日期: {record.get('fill_date', 'Unknown')}")
            click.echo(f"    品質: {record.get('quality_score', 0):.1f}/100")
            if record.get('contract_version'):
                click.echo(f"    契約: {record.get('contract_version')} ({record.get('contract_amount', 0):,})")
        
    except Exception as e:
        click.echo(f"❌ 查詢失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--output', '-o', type=click.Path(), help='輸出 JSON 檔案路徑')
def stats():
    """顯示資料庫統計資訊"""
    try:
        converter = ExcelConverterCLI()
        
        # 獲取統計資訊
        statistics = converter.get_statistics()
        
        # 輸出結果
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(statistics, f, indent=2, ensure_ascii=False, default=str)
            click.echo(f"📄 統計資訊已儲存到: {output}")
        
        # 顯示統計
        click.echo("📊 資料庫統計資訊:")
        click.echo(f"   總記錄數: {statistics.get('total_records', 0)}")
        click.echo(f"   日報表: {statistics.get('daily_reports', 0)}")
        click.echo(f"   週報表: {statistics.get('weekly_reports', 0)}")
        click.echo(f"   月報表: {statistics.get('monthly_reports', 0)}")
        click.echo(f"   平均品質分數: {statistics.get('average_quality_score', 0):.1f}/100")
        
        if statistics.get('contract_distribution'):
            click.echo("   契約版本分布:")
            for version, count in statistics['contract_distribution'].items():
                click.echo(f"     {version}: {count} 筆")
        
    except Exception as e:
        click.echo(f"❌ 統計資訊獲取失敗: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def test():
    """執行系統測試"""
    try:
        # 導入測試系統
        from test_enhanced_parser import EnhancedParserTestSystem
        
        click.echo("🧪 開始執行系統測試...")
        
        test_system = EnhancedParserTestSystem()
        test_report = test_system.run_comprehensive_tests()
        
        # 顯示測試結果
        click.echo(f"\n🎊 測試執行完成!")
        click.echo(f"📊 測試摘要:")
        click.echo(f"   總測試數: {test_report['summary']['total_tests']}")
        click.echo(f"   ✅ 通過: {test_report['summary']['passed_tests']}")
        click.echo(f"   ❌ 失敗: {test_report['summary']['failed_tests']}")
        click.echo(f"   💥 錯誤: {test_report['summary']['error_tests']}")
        click.echo(f"   📈 成功率: {test_report['summary']['success_rate']:.1%}")
        click.echo(f"   🏆 整體狀態: {test_report['overall_status']}")
        
        if test_report['overall_status'] != 'PASSED':
            sys.exit(1)
        
    except Exception as e:
        click.echo(f"❌ 測試執行失敗: {str(e)}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()