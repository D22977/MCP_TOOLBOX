#!/usr/bin/env python3
"""
日期比對分析器
比對相同日期的監造報表與營造報表差異
"""

import sys
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
import json

sys.path.append('.')
sys.path.append('src')

from src.database.database_manager import DatabaseManager

class DateComparisonAnalyzer:
    """日期比對分析器"""
    
    def __init__(self, db_path: str = "excel_reports.db"):
        self.db_manager = DatabaseManager(db_path)
        print("🔍 日期比對分析器已初始化")
    
    def find_same_date_reports(self, target_date: str = None) -> Dict[str, Any]:
        """查找相同日期的監造和營造報表"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            if target_date:
                # 查找指定日期
                dates_to_check = [target_date]
            else:
                # 查找所有有監造報表的日期
                cursor.execute('SELECT DISTINCT report_date FROM supervision_reports WHERE report_date IS NOT NULL ORDER BY report_date')
                dates_to_check = [row[0] for row in cursor.fetchall()]
            
            comparison_results = []
            
            for check_date in dates_to_check:
                # 查找監造報表
                cursor.execute('''
                    SELECT id, filename, supervision_type, report_date 
                    FROM supervision_reports 
                    WHERE report_date = ?
                    ORDER BY supervision_type, filename
                ''', (check_date,))
                supervision_reports = [dict(zip([col[0] for col in cursor.description], row)) for row in cursor.fetchall()]
                
                # 查找營造報表
                cursor.execute('''
                    SELECT id, source_file_name as filename, report_type, fill_date as report_date
                    FROM report_data 
                    WHERE fill_date = ? AND is_cover_sheet = FALSE
                    ORDER BY report_type, source_file_name
                ''', (check_date,))
                construction_reports = [dict(zip([col[0] for col in cursor.description], row)) for row in cursor.fetchall()]
                
                if supervision_reports or construction_reports:
                    comparison_results.append({
                        'date': check_date,
                        'supervision_reports': supervision_reports,
                        'construction_reports': construction_reports,
                        'supervision_count': len(supervision_reports),
                        'construction_count': len(construction_reports),
                        'has_both': len(supervision_reports) > 0 and len(construction_reports) > 0
                    })
            
            conn.close()
            return {
                'success': True,
                'total_dates': len(comparison_results),
                'dates_with_both': sum(1 for r in comparison_results if r['has_both']),
                'comparison_results': comparison_results
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"查找相同日期報表失敗: {str(e)}"
            }
    
    def analyze_date_differences(self, limit_dates: int = 10) -> Dict[str, Any]:
        """分析日期差異"""
        print(f"🔍 開始分析日期差異（限制 {limit_dates} 個日期）")
        
        # 查找相同日期的報表
        same_date_results = self.find_same_date_reports()
        
        if not same_date_results.get('success'):
            return same_date_results
        
        comparison_results = same_date_results['comparison_results'][:limit_dates]
        
        print(f"📊 找到 {len(comparison_results)} 個日期需要比對")
        
        detailed_analysis = []
        
        for i, date_result in enumerate(comparison_results, 1):
            date = date_result['date']
            supervision_reports = date_result['supervision_reports']
            construction_reports = date_result['construction_reports']
            
            print(f"📅 [{i}/{len(comparison_results)}] 分析日期: {date}")
            print(f"   監造報表: {len(supervision_reports)} 個")
            print(f"   營造報表: {len(construction_reports)} 個")
            
            # 詳細分析
            analysis = {
                'date': date,
                'supervision_reports': supervision_reports,
                'construction_reports': construction_reports,
                'analysis': {
                    'supervision_types': {},
                    'construction_types': {},
                    'coverage_analysis': {},
                    'potential_matches': []
                }
            }
            
            # 分析監造報表類型分布
            for report in supervision_reports:
                report_type = report['supervision_type']
                analysis['analysis']['supervision_types'][report_type] = analysis['analysis']['supervision_types'].get(report_type, 0) + 1
            
            # 分析營造報表類型分布
            for report in construction_reports:
                report_type = report['report_type']
                analysis['analysis']['construction_types'][report_type] = analysis['analysis']['construction_types'].get(report_type, 0) + 1
            
            # 覆蓋率分析
            analysis['analysis']['coverage_analysis'] = {
                'has_supervision': len(supervision_reports) > 0,
                'has_construction': len(construction_reports) > 0,
                'has_both': len(supervision_reports) > 0 and len(construction_reports) > 0,
                'supervision_only': len(supervision_reports) > 0 and len(construction_reports) == 0,
                'construction_only': len(supervision_reports) == 0 and len(construction_reports) > 0,
                'coverage_status': self._determine_coverage_status(len(supervision_reports), len(construction_reports))
            }
            
            # 潛在匹配分析
            analysis['analysis']['potential_matches'] = self._find_potential_matches(supervision_reports, construction_reports)
            
            detailed_analysis.append(analysis)
            
            # 顯示分析結果
            coverage = analysis['analysis']['coverage_analysis']
            print(f"   狀態: {coverage['coverage_status']}")
            if coverage['has_both']:
                matches = analysis['analysis']['potential_matches']
                print(f"   潛在匹配: {len(matches)} 對")
        
        return {
            'success': True,
            'analysis_date': datetime.now().isoformat(),
            'total_dates_analyzed': len(detailed_analysis),
            'summary': self._generate_summary(detailed_analysis),
            'detailed_analysis': detailed_analysis
        }
    
    def _determine_coverage_status(self, supervision_count: int, construction_count: int) -> str:
        """判斷覆蓋狀態"""
        if supervision_count > 0 and construction_count > 0:
            return "完整覆蓋"
        elif supervision_count > 0 and construction_count == 0:
            return "僅監造"
        elif supervision_count == 0 and construction_count > 0:
            return "僅營造"
        else:
            return "無資料"
    
    def _find_potential_matches(self, supervision_reports: List[Dict], construction_reports: List[Dict]) -> List[Dict]:
        """找到潛在的匹配對"""
        matches = []
        
        for supervision in supervision_reports:
            for construction in construction_reports:
                # 簡單的匹配邏輯：相同日期就是潛在匹配
                match_score = self._calculate_match_score(supervision, construction)
                
                if match_score > 0:
                    matches.append({
                        'supervision_id': supervision['id'],
                        'construction_id': construction['id'],
                        'supervision_type': supervision['supervision_type'],
                        'construction_type': construction['report_type'],
                        'match_score': match_score,
                        'match_reason': self._get_match_reason(supervision, construction)
                    })
        
        # 按匹配分數排序
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches
    
    def _calculate_match_score(self, supervision: Dict, construction: Dict) -> float:
        """計算匹配分數"""
        score = 0.0
        
        # 基本分數：相同日期
        score += 1.0
        
        # 類型匹配加分
        if supervision['supervision_type'] == '日報' and construction['report_type'] == 'daily':
            score += 0.5
        elif supervision['supervision_type'] == '週報' and construction['report_type'] == 'weekly':
            score += 0.5
        elif supervision['supervision_type'] == '月報' and construction['report_type'] == 'monthly':
            score += 0.5
        
        return score
    
    def _get_match_reason(self, supervision: Dict, construction: Dict) -> str:
        """獲取匹配原因"""
        reasons = ["相同日期"]
        
        if supervision['supervision_type'] == '日報' and construction['report_type'] == 'daily':
            reasons.append("類型匹配(日報)")
        elif supervision['supervision_type'] == '週報' and construction['report_type'] == 'weekly':
            reasons.append("類型匹配(週報)")
        elif supervision['supervision_type'] == '月報' and construction['report_type'] == 'monthly':
            reasons.append("類型匹配(月報)")
        
        return ", ".join(reasons)
    
    def _generate_summary(self, detailed_analysis: List[Dict]) -> Dict[str, Any]:
        """生成摘要統計"""
        total_dates = len(detailed_analysis)
        
        coverage_stats = {
            "完整覆蓋": 0,
            "僅監造": 0,
            "僅營造": 0,
            "無資料": 0
        }
        
        total_supervision = 0
        total_construction = 0
        total_matches = 0
        
        for analysis in detailed_analysis:
            coverage_status = analysis['analysis']['coverage_analysis']['coverage_status']
            coverage_stats[coverage_status] += 1
            
            total_supervision += len(analysis['supervision_reports'])
            total_construction += len(analysis['construction_reports'])
            total_matches += len(analysis['analysis']['potential_matches'])
        
        return {
            'total_dates': total_dates,
            'coverage_distribution': coverage_stats,
            'total_supervision_reports': total_supervision,
            'total_construction_reports': total_construction,
            'total_potential_matches': total_matches,
            'coverage_rate': coverage_stats["完整覆蓋"] / total_dates if total_dates > 0 else 0,
            'average_matches_per_date': total_matches / total_dates if total_dates > 0 else 0
        }
    
    def generate_comparison_report(self, output_file: str = "date_comparison_report.json"):
        """生成比對報告"""
        print("📋 開始生成日期比對報告")
        
        # 執行分析
        analysis_result = self.analyze_date_differences(limit_dates=20)
        
        if not analysis_result.get('success'):
            print(f"❌ 分析失敗: {analysis_result.get('error')}")
            return
        
        # 儲存報告
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        
        # 顯示摘要
        summary = analysis_result['summary']
        print(f"\n📊 日期比對分析摘要:")
        print(f"   分析日期數: {summary['total_dates']}")
        print(f"   監造報表總數: {summary['total_supervision_reports']}")
        print(f"   營造報表總數: {summary['total_construction_reports']}")
        print(f"   潛在匹配對: {summary['total_potential_matches']}")
        print(f"   完整覆蓋率: {summary['coverage_rate']:.1%}")
        
        print(f"\n📋 覆蓋狀態分布:")
        for status, count in summary['coverage_distribution'].items():
            print(f"   {status}: {count} 個日期")
        
        print(f"\n✅ 報告已儲存至: {output_file}")


def main():
    """主函數"""
    print("🔍 日期比對分析器")
    print("=" * 50)
    
    analyzer = DateComparisonAnalyzer()
    
    # 生成比對報告
    analyzer.generate_comparison_report()


if __name__ == '__main__':
    main()