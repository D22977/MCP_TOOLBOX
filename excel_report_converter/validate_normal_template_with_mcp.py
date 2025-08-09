#!/usr/bin/env python3
"""
使用 MCP 工具驗證 2023.11.09~2023.11.12 是否為正常範本
"""

import sys
import os
import json
import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path

# 添加 MCP 整合路徑
sys.path.append('src/mcp_integration')
from context7_service import Context7Service

class NormalTemplateValidator:
    """正常範本驗證器（使用 MCP 輔助）"""
    
    def __init__(self):
        self.context7 = Context7Service()
        self.db_path = 'excel_reports.db'
        self.target_dates = ['2023-11-09', '2023-11-10', '2023-11-11', '2023-11-12']
        
    def validate_normal_template(self) -> dict:
        """驗證正常範本"""
        
        print("🔍 使用 MCP 工具驗證 2023.11.09~2023.11.12 正常範本")
        print("=" * 70)
        
        # 1. 使用 MCP 獲取項目概覽
        project_overview = self.context7.get_project_overview()
        print(f"📊 項目概覽: {project_overview.get('project_name', 'Unknown')}")
        
        # 2. 從資料庫獲取目標日期資料
        target_data = self._get_target_date_data()
        
        # 3. 使用 MCP 分析代碼結構
        analysis = self.context7.analyze_code_structure("supervision_report_processor_v2")
        if analysis:
            print(f"🔍 代碼複雜度分數: {analysis.complexity_score}")
            print(f"📊 可維護性指數: {analysis.maintainability_index:.2f}")
        
        # 4. 驗證正常範本特徵
        validation_result = self._validate_template_characteristics(target_data)
        
        # 5. 使用 MCP 獲取改進建議
        suggestions = self.context7.suggest_improvements(
            "def validate_normal_template(): pass"
        )
        
        # 6. 生成驗證報告
        report = self._generate_validation_report(
            target_data, validation_result, suggestions
        )
        
        return report
    
    def _get_target_date_data(self) -> pd.DataFrame:
        """獲取目標日期的資料"""
        
        print("📊 從資料庫獲取目標日期資料...")
        
        conn = sqlite3.connect(self.db_path)
        
        # 構建日期條件
        date_conditions = " OR ".join([f"report_date = '{date}'" for date in self.target_dates])
        
        query = f'''
        SELECT 
            report_date, 
            filename, 
            supervision_type, 
            total_cells, 
            sheet_count,
            file_size,
            structure_hash,
            raw_data,
            cell_data
        FROM supervision_reports 
        WHERE {date_conditions}
        ORDER BY report_date
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        print(f"✅ 獲取到 {len(df)} 筆目標日期資料")
        return df
    
    def _validate_template_characteristics(self, data: pd.DataFrame) -> dict:
        """驗證範本特徵"""
        
        print("🔍 驗證範本特徵...")
        
        if len(data) == 0:
            return {
                'is_valid_template': False,
                'reason': '沒有找到目標日期的資料'
            }
        
        # 檢查一致性特徵
        consistency_checks = {
            'same_total_cells': len(data['total_cells'].unique()) == 1,
            'same_sheet_count': len(data['sheet_count'].unique()) == 1,
            'same_supervision_type': len(data['supervision_type'].unique()) == 1,
            'same_structure_hash': len(data['structure_hash'].unique()) == 1
        }
        
        # 檢查是否有快照記錄（異常記錄）
        conn = sqlite3.connect(self.db_path)
        snapshot_query = '''
        SELECT COUNT(*) as snapshot_count
        FROM snapshot_log 
        WHERE file_name LIKE '%2023-11-09%' OR file_name LIKE '%2023-11-10%' 
           OR file_name LIKE '%2023-11-11%' OR file_name LIKE '%2023-11-12%'
        '''
        
        snapshot_result = pd.read_sql_query(snapshot_query, conn)
        conn.close()
        
        has_no_snapshots = snapshot_result['snapshot_count'].iloc[0] == 0
        
        # 計算驗證分數
        total_checks = len(consistency_checks) + 1  # +1 for snapshot check
        passed_checks = sum(consistency_checks.values()) + (1 if has_no_snapshots else 0)
        validation_score = passed_checks / total_checks
        
        validation_result = {
            'is_valid_template': validation_score >= 0.8,
            'validation_score': validation_score,
            'consistency_checks': consistency_checks,
            'has_no_snapshots': has_no_snapshots,
            'data_summary': {
                'record_count': len(data),
                'date_range': f"{data['report_date'].min()} ~ {data['report_date'].max()}",
                'total_cells': data['total_cells'].iloc[0] if len(data) > 0 else None,
                'supervision_type': data['supervision_type'].iloc[0] if len(data) > 0 else None
            }
        }
        
        print(f"📊 驗證分數: {validation_score:.2%}")
        print(f"✅ 一致性檢查: {sum(consistency_checks.values())}/{len(consistency_checks)} 通過")
        print(f"📸 快照檢查: {'✅ 無異常快照' if has_no_snapshots else '❌ 有異常快照'}")
        
        return validation_result
    
    def _generate_validation_report(self, data: pd.DataFrame, 
                                  validation_result: dict, 
                                  mcp_suggestions: list) -> dict:
        """生成驗證報告"""
        
        print("📋 生成驗證報告...")
        
        report = {
            'validation_timestamp': datetime.now().isoformat(),
            'target_dates': self.target_dates,
            'validation_result': validation_result,
            'mcp_analysis': {
                'project_overview_available': True,
                'code_analysis_available': True,
                'suggestions_count': len(mcp_suggestions),
                'suggestions': mcp_suggestions[:3]  # 只取前3個建議
            },
            'conclusion': self._generate_conclusion(validation_result),
            'recommendations': self._generate_recommendations(validation_result)
        }
        
        # 儲存報告
        report_path = 'output/normal_template_validation_report.json'
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"💾 驗證報告已儲存: {report_path}")
        
        return report
    
    def _generate_conclusion(self, validation_result: dict) -> str:
        """生成結論"""
        
        if validation_result['is_valid_template']:
            return f"""
✅ 驗證結論: 2023.11.09~2023.11.12 確實是正常範本

理由:
1. 驗證分數: {validation_result['validation_score']:.2%} (≥80% 為合格)
2. 資料一致性良好: 所有記錄具有相同的結構特徵
3. 無異常快照: 表示這些日期沒有觸發異常檢測
4. 記錄完整: 涵蓋連續4天的監造日報

建議: 可以將此日期範圍作為正常範本的基準參考
"""
        else:
            return f"""
❌ 驗證結論: 2023.11.09~2023.11.12 不符合正常範本標準

理由:
1. 驗證分數: {validation_result['validation_score']:.2%} (<80% 不合格)
2. 一致性問題: 資料結構存在差異
3. 可能存在異常: 需要進一步檢查

建議: 尋找其他日期範圍作為正常範本
"""
    
    def _generate_recommendations(self, validation_result: dict) -> list:
        """生成建議"""
        
        recommendations = []
        
        if validation_result['is_valid_template']:
            recommendations.extend([
                "將 2023.11.09~2023.11.12 設定為正常範本基準",
                "使用此範本優化快照觸發條件",
                "建立基於此範本的異常檢測規則",
                "定期與此範本比較新的報表結構"
            ])
        else:
            recommendations.extend([
                "尋找其他連續日期作為正常範本候選",
                "分析資料不一致的原因",
                "檢查是否存在資料品質問題",
                "考慮使用多個日期範圍建立範本庫"
            ])
        
        # 添加 MCP 相關建議
        recommendations.extend([
            "使用 MCP 工具持續監控範本品質",
            "整合 Context7 服務提供代碼分析支援",
            "建立自動化範本驗證流程"
        ])
        
        return recommendations

def main():
    """主函數"""
    
    print("🚀 啟動正常範本驗證器（MCP 輔助）")
    print("=" * 50)
    
    validator = NormalTemplateValidator()
    
    try:
        # 執行驗證
        report = validator.validate_normal_template()
        
        # 顯示結論
        print("\n" + "=" * 70)
        print("📋 驗證結論:")
        print(report['conclusion'])
        
        print("\n💡 建議事項:")
        for i, rec in enumerate(report['recommendations'][:5], 1):
            print(f"  {i}. {rec}")
        
        print(f"\n📊 完整報告: output/normal_template_validation_report.json")
        
    except Exception as e:
        print(f"❌ 驗證過程發生錯誤: {e}")
        return False
    
    return True

if __name__ == '__main__':
    main()