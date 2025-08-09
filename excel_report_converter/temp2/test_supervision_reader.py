#!/usr/bin/env python3
"""
測試監造報表讀取器
"""

import sys
import os
sys.path.append('.')
sys.path.append('src')
sys.path.append('../MCP_Toolbox')

from src.supervision_processor import SupervisionReportProcessor

def main():
    print("🏗️ 開始讀取監造報表")
    print("=" * 50)
    
    # 初始化處理器
    processor = SupervisionReportProcessor()
    
    # 處理監造報表目錄
    supervision_dir = 'file_convert/監造日周月報表'
    print(f'🔍 讀取目錄: {supervision_dir}')
    
    # 執行處理
    results = processor.process_supervision_directory(supervision_dir)
    
    print('\n📊 監造報表讀取結果:')
    print(f'總檔案數: {results.get("total_files", 0)}')
    print(f'成功處理: {results.get("processed_files", 0)}')
    print(f'處理失敗: {results.get("failed_files", 0)}')
    
    if results.get('errors'):
        print('\n❌ 錯誤詳情:')
        for error in results['errors'][:5]:  # 只顯示前5個錯誤
            print(f'  - {error["file"]}: {error["error"]}')
    
    if results.get('supervision_reports'):
        print('\n✅ 成功處理的報表:')
        for i, report in enumerate(results['supervision_reports'][:5], 1):  # 只顯示前5個
            summary = report.get('analysis_summary', {})
            print(f'  {i}. {report["file_info"]["filename"]}')
            print(f'     類型: {summary.get("supervision_type", "未知")}')
            print(f'     日期: {summary.get("report_date", "未知")}')
            print(f'     ID: {report.get("supervision_id", "未知")}')
            print()
    
    # 顯示資料庫統計
    try:
        from src.database.database_manager import DatabaseManager
        db_manager = DatabaseManager()
        
        # 查詢監造報表統計
        supervision_stats = db_manager.query_supervision_reports(limit=100)
        print(f'\n📈 資料庫中的監造報表總數: {len(supervision_stats)}')
        
        # 按類型統計
        type_counts = {}
        for report in supervision_stats:
            report_type = report.get('supervision_type', '未知')
            type_counts[report_type] = type_counts.get(report_type, 0) + 1
        
        print('\n📋 監造報表類型分布:')
        for report_type, count in type_counts.items():
            print(f'  {report_type}: {count} 個')
            
    except Exception as e:
        print(f'\n⚠️ 資料庫統計查詢失敗: {str(e)}')

if __name__ == '__main__':
    main()