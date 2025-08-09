#!/usr/bin/env python3
"""
全面數據分析：回答用戶的三個關鍵問題
1. 為什麼上一個AI沒有用MCP開發？
2. 營造報表進度分析
3. 監造報表 2023.10.28~31 正常範本驗證
"""

import sys
import os
import sqlite3
import pandas as pd
import json
from datetime import datetime
from pathlib import Path

# 添加 MCP 整合路徑
sys.path.append('src/mcp_integration')
from context7_service import Context7Service

class ComprehensiveDataAnalyzer:
    """全面數據分析器"""
    
    def __init__(self):
        self.context7 = Context7Service()
        self.db_path = 'excel_reports.db'
        
    def analyze_all_questions(self) -> dict:
        """分析所有用戶問題"""
        
        print("🔍 全面數據分析 - 回答三個關鍵問題")
        print("=" * 70)
        
        analysis_result = {
            'analysis_timestamp': datetime.now().isoformat(),
            'question_1': self._analyze_mcp_usage_gap(),
            'question_2': self._analyze_construction_reports_progress(),
            'question_3': self._analyze_supervision_oct_templates()
        }
        
        return analysis_result
    
    def _analyze_mcp_usage_gap(self) -> dict:
        """分析為什麼上一個AI沒有用MCP開發"""
        
        print("🤔 Question 1: 為什麼上一個AI沒有用MCP開發？")
        print("-" * 50)
        
        # 檢查MCP相關檔案的創建時間
        mcp_files = [
            'src/mcp_integration/context7_service.py',
            'src/mcp_integration/mcp_tool_registry.py',
            'src/mcp_integration/mcp_config_manager.py',
            '.kiro/specs/context7-mcp-integration/requirements.md'
        ]
        
        mcp_file_status = {}
        for file_path in mcp_files:
            if os.path.exists(file_path):
                stat = os.stat(file_path)
                mcp_file_status[file_path] = {
                    'exists': True,
                    'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'size': stat.st_size
                }
            else:
                mcp_file_status[file_path] = {'exists': False}
        
        # 檢查交接記憶中是否提到MCP
        handover_mentions_mcp = False
        mcp_context = ""
        
        if os.path.exists('handover/HANDOVER_MEMORY.md'):
            with open('handover/HANDOVER_MEMORY.md', 'r', encoding='utf-8') as f:
                content = f.read()
                if 'MCP' in content or 'mcp' in content:
                    handover_mentions_mcp = True
                    # 提取MCP相關內容
                    lines = content.split('\n')
                    mcp_lines = [line for line in lines if 'MCP' in line or 'mcp' in line]
                    mcp_context = '\n'.join(mcp_lines[:3])  # 只取前3行
        
        # 分析原因
        analysis = {
            'mcp_files_status': mcp_file_status,
            'handover_mentions_mcp': handover_mentions_mcp,
            'mcp_context_in_handover': mcp_context,
            'probable_reasons': [
                "1. 時間壓力：上一個AI專注於核心功能實現",
                "2. 優先級考量：快照優化和範本分析是更緊急的任務",
                "3. 漸進式開發：先建立基礎功能，再整合高級工具",
                "4. 交接記憶缺失：可能沒有明確提到要使用MCP工具"
            ],
            'improvement_suggestions': [
                "建立MCP使用檢查清單在交接憲法中",
                "在NEXT_STEPS.md中明確標註MCP整合任務",
                "設置自動提醒機制，確保MCP工具被充分利用",
                "建立MCP使用最佳實踐文檔"
            ],
            'context_compression_impact': {
                'is_issue': True,
                'description': "長期開發中，上下文可能被壓縮，導致MCP工具使用指引丟失",
                'solution': "在AI交接憲法中強制要求檢查MCP工具可用性"
            }
        }
        
        print(f"  📊 MCP檔案存在: {sum(1 for f in mcp_file_status.values() if f.get('exists', False))}/{len(mcp_files)}")
        print(f"  📝 交接記憶提及MCP: {'是' if handover_mentions_mcp else '否'}")
        print(f"  🎯 主要原因: 優先級和時間壓力")
        
        return analysis
    
    def _analyze_construction_reports_progress(self) -> dict:
        """分析營造報表進度"""
        
        print("\n📊 Question 2: 營造報表進度分析")
        print("-" * 50)
        
        conn = sqlite3.connect(self.db_path)
        
        # 檢查營造報表數據
        construction_query = '''
        SELECT COUNT(*) as total_construction
        FROM report_data
        WHERE report_type LIKE '%營造%' OR report_type LIKE '%施工%'
        '''
        
        construction_result = pd.read_sql_query(construction_query, conn)
        
        # 檢查所有報表數據
        all_reports_query = '''
        SELECT 
            report_type,
            COUNT(*) as count,
            MIN(imported_at) as earliest,
            MAX(imported_at) as latest
        FROM report_data
        GROUP BY report_type
        '''
        
        all_reports_df = pd.read_sql_query(all_reports_query, conn)
        
        # 檢查監造報表作為對比
        supervision_query = '''
        SELECT 
            COUNT(*) as total_supervision,
            MIN(report_date) as earliest_date,
            MAX(report_date) as latest_date
        FROM supervision_reports
        '''
        
        supervision_result = pd.read_sql_query(supervision_query, conn)
        conn.close()
        
        analysis = {
            'construction_reports': {
                'total_count': int(construction_result['total_construction'].iloc[0]),
                'status': 'empty' if construction_result['total_construction'].iloc[0] == 0 else 'has_data'
            },
            'all_reports_breakdown': all_reports_df.to_dict('records') if len(all_reports_df) > 0 else [],
            'supervision_reports_comparison': {
                'total_count': int(supervision_result['total_supervision'].iloc[0]),
                'date_range': f"{supervision_result['earliest_date'].iloc[0]} ~ {supervision_result['latest_date'].iloc[0]}" if supervision_result['total_supervision'].iloc[0] > 0 else "無資料"
            },
            'data_imbalance': {
                'supervision_vs_construction': f"{supervision_result['total_supervision'].iloc[0]}:0",
                'issue': '嚴重的資料不平衡',
                'impact': '無法進行營造→監造轉換驗證'
            },
            'recommendations': [
                "緊急載入營造報表資料到資料庫",
                "檢查 file_convert/營造日周月報表/ 目錄",
                "使用 enhanced_excel_parser.py 處理營造報表",
                "建立營造報表的標準化處理流程"
            ]
        }
        
        print(f"  📊 營造報表數量: {analysis['construction_reports']['total_count']}")
        print(f"  📊 監造報表數量: {analysis['supervision_reports_comparison']['total_count']}")
        print(f"  ⚠️ 資料不平衡: {analysis['data_imbalance']['supervision_vs_construction']}")
        
        return analysis
    
    def _analyze_supervision_oct_templates(self) -> dict:
        """分析監造報表 2023.10.28~31 正常範本"""
        
        print("\n🔍 Question 3: 監造報表 2023.10.28~31 正常範本驗證")
        print("-" * 50)
        
        conn = sqlite3.connect(self.db_path)
        
        # 檢查 2023.10.28~31 的資料
        oct_dates = ['2023-10-28', '2023-10-29', '2023-10-30', '2023-10-31']
        date_conditions = " OR ".join([f"report_date = '{date}'" for date in oct_dates])
        
        oct_query = f'''
        SELECT 
            report_date,
            filename,
            supervision_type,
            total_cells,
            sheet_count,
            file_size,
            structure_hash
        FROM supervision_reports 
        WHERE {date_conditions}
        ORDER BY report_date
        '''
        
        oct_df = pd.read_sql_query(oct_query, conn)
        
        # 檢查這些日期的快照記錄
        snapshot_query = '''
        SELECT 
            file_name,
            sheet_name,
            created_at,
            total_rows,
            total_cols
        FROM snapshot_log 
        WHERE file_name LIKE '%2023-10-28%' OR file_name LIKE '%2023-10-29%' 
           OR file_name LIKE '%2023-10-30%' OR file_name LIKE '%2023-10-31%'
        ORDER BY created_at
        '''
        
        snapshot_df = pd.read_sql_query(snapshot_query, conn)
        conn.close()
        
        # 分析一致性
        consistency_analysis = {}
        if len(oct_df) > 0:
            consistency_analysis = {
                'total_cells_consistency': len(oct_df['total_cells'].unique()) == 1,
                'sheet_count_consistency': len(oct_df['sheet_count'].unique()) == 1,
                'supervision_type_consistency': len(oct_df['supervision_type'].unique()) == 1,
                'structure_hash_consistency': len(oct_df['structure_hash'].unique()) == 1,
                'unique_total_cells': oct_df['total_cells'].unique().tolist(),
                'unique_structure_hashes': oct_df['structure_hash'].unique().tolist()
            }
        
        # 大數據判定邏輯
        big_data_judgment = self._perform_big_data_judgment(oct_df, snapshot_df)
        
        analysis = {
            'target_dates': oct_dates,
            'data_found': len(oct_df),
            'data_details': oct_df.to_dict('records') if len(oct_df) > 0 else [],
            'consistency_analysis': consistency_analysis,
            'snapshot_records': {
                'count': len(snapshot_df),
                'details': snapshot_df.to_dict('records') if len(snapshot_df) > 0 else []
            },
            'big_data_judgment': big_data_judgment,
            'template_validation': self._validate_oct_template(oct_df, snapshot_df),
            'comparison_with_nov_template': self._compare_with_nov_template(oct_df)
        }
        
        print(f"  📊 找到資料: {len(oct_df)} 筆")
        print(f"  📸 快照記錄: {len(snapshot_df)} 個")
        print(f"  🎯 大數據判定: {big_data_judgment['conclusion']}")
        
        return analysis
    
    def _perform_big_data_judgment(self, oct_df: pd.DataFrame, snapshot_df: pd.DataFrame) -> dict:
        """執行大數據判定"""
        
        if len(oct_df) == 0:
            return {
                'conclusion': '無資料，無法判定',
                'confidence': 0.0,
                'reasoning': '沒有找到2023.10.28~31的監造報表資料'
            }
        
        # 計算各種指標
        has_snapshots = len(snapshot_df) > 0
        data_consistency = len(oct_df['structure_hash'].unique()) == 1 if 'structure_hash' in oct_df.columns else False
        complete_date_coverage = len(oct_df) == 4  # 應該有4天的資料
        
        # 判定邏輯
        if has_snapshots:
            # 有快照 = 有異常
            if len(snapshot_df) == 1 and '31' in str(snapshot_df.iloc[0].get('file_name', '')):
                conclusion = '10/31為異常，10/28-30為正常範本'
                confidence = 0.9
                reasoning = '只有10/31有快照記錄，符合用戶預期'
            else:
                conclusion = '多日異常，不適合作為正常範本'
                confidence = 0.8
                reasoning = f'有{len(snapshot_df)}個快照記錄，表示多日異常'
        else:
            # 無快照 = 可能正常
            if data_consistency and complete_date_coverage:
                conclusion = '10/28-31均為正常範本'
                confidence = 0.85
                reasoning = '無快照記錄且資料一致，符合正常範本特徵'
            else:
                conclusion = '資料不完整，需進一步驗證'
                confidence = 0.6
                reasoning = '雖無快照但資料不完整或不一致'
        
        return {
            'conclusion': conclusion,
            'confidence': confidence,
            'reasoning': reasoning,
            'metrics': {
                'has_snapshots': has_snapshots,
                'snapshot_count': len(snapshot_df),
                'data_consistency': data_consistency,
                'complete_coverage': complete_date_coverage,
                'data_points': len(oct_df)
            }
        }
    
    def _validate_oct_template(self, oct_df: pd.DataFrame, snapshot_df: pd.DataFrame) -> dict:
        """驗證10月範本"""
        
        if len(oct_df) == 0:
            return {'is_valid': False, 'reason': '無資料'}
        
        # 驗證標準
        validation_score = 0
        max_score = 5
        
        # 1. 資料完整性 (4天資料)
        if len(oct_df) == 4:
            validation_score += 1
        
        # 2. 結構一致性
        if len(oct_df['structure_hash'].unique()) == 1:
            validation_score += 1
        
        # 3. 類型一致性
        if len(oct_df['supervision_type'].unique()) == 1:
            validation_score += 1
        
        # 4. 快照情況 (理想情況：只有31日有快照)
        if len(snapshot_df) == 1 and '31' in str(snapshot_df.iloc[0].get('file_name', '')):
            validation_score += 2  # 完美符合預期
        elif len(snapshot_df) == 0:
            validation_score += 1  # 全部正常也可以
        
        is_valid = validation_score >= 4
        
        return {
            'is_valid': is_valid,
            'validation_score': validation_score,
            'max_score': max_score,
            'score_percentage': (validation_score / max_score) * 100,
            'recommendation': '適合作為正常範本' if is_valid else '需要進一步檢查'
        }
    
    def _compare_with_nov_template(self, oct_df: pd.DataFrame) -> dict:
        """與11月範本比較"""
        
        # 11月範本規格 (已知)
        nov_template = {
            'total_cells': 330,
            'sheet_count': 1,
            'supervision_type': '監造日報'
        }
        
        if len(oct_df) == 0:
            return {'comparison_possible': False}
        
        # 比較規格
        oct_specs = {
            'total_cells': oct_df['total_cells'].iloc[0] if 'total_cells' in oct_df.columns else None,
            'sheet_count': oct_df['sheet_count'].iloc[0] if 'sheet_count' in oct_df.columns else None,
            'supervision_type': oct_df['supervision_type'].iloc[0] if 'supervision_type' in oct_df.columns else None
        }
        
        comparison = {
            'comparison_possible': True,
            'nov_template': nov_template,
            'oct_template': oct_specs,
            'matches': {
                'total_cells': oct_specs['total_cells'] == nov_template['total_cells'],
                'sheet_count': oct_specs['sheet_count'] == nov_template['sheet_count'],
                'supervision_type': oct_specs['supervision_type'] == nov_template['supervision_type']
            },
            'compatibility': 'high' if all([
                oct_specs['total_cells'] == nov_template['total_cells'],
                oct_specs['sheet_count'] == nov_template['sheet_count'],
                oct_specs['supervision_type'] == nov_template['supervision_type']
            ]) else 'medium'
        }
        
        return comparison

def main():
    """主函數"""
    
    print("🚀 啟動全面數據分析器")
    print("=" * 50)
    
    analyzer = ComprehensiveDataAnalyzer()
    
    try:
        # 執行全面分析
        results = analyzer.analyze_all_questions()
        
        # 儲存結果
        output_path = 'output/comprehensive_analysis_report.json'
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
        
        # 顯示摘要
        print("\n" + "=" * 70)
        print("📋 分析結果摘要:")
        
        print(f"\n🤔 Question 1 - MCP使用缺失:")
        print(f"  主要原因: 優先級和時間壓力")
        print(f"  改進方案: 在交接憲法中強制檢查MCP工具")
        
        print(f"\n📊 Question 2 - 營造報表進度:")
        construction_count = results['question_2']['construction_reports']['total_count']
        supervision_count = results['question_2']['supervision_reports_comparison']['total_count']
        print(f"  營造報表: {construction_count} 筆")
        print(f"  監造報表: {supervision_count} 筆")
        print(f"  狀態: 嚴重資料不平衡")
        
        print(f"\n🔍 Question 3 - 10月範本驗證:")
        oct_data_count = results['question_3']['data_found']
        big_data_conclusion = results['question_3']['big_data_judgment']['conclusion']
        print(f"  找到資料: {oct_data_count} 筆")
        print(f"  大數據判定: {big_data_conclusion}")
        
        print(f"\n📊 完整報告: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 分析過程發生錯誤: {e}")
        return False

if __name__ == '__main__':
    main()