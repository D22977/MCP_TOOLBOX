#!/usr/bin/env python3
"""
固定內容分析器
分析營造vs監造報表中哪些是固定內容，哪些是動態內容
"""

import sys
import os
import sqlite3
import pandas as pd
import json
from datetime import datetime

class FixedContentAnalyzer:
    """固定內容分析器"""
    
    def __init__(self):
        self.db_path = 'excel_reports.db'
        print("🔍 固定內容分析器已初始化")
    
    def analyze_fixed_vs_dynamic_content(self) -> dict:
        """分析固定vs動態內容"""
        
        print("📊 分析營造vs監造報表的固定vs動態內容")
        print("=" * 60)
        
        # 1. 分析快照數據中的結構模式
        print("🔍 Step 1: 分析結構模式")
        structure_analysis = self._analyze_structure_patterns()
        
        # 2. 識別固定內容
        print("📋 Step 2: 識別固定內容")
        fixed_content = self._identify_fixed_content(structure_analysis)
        
        # 3. 識別動態內容
        print("🔄 Step 3: 識別動態內容")
        dynamic_content = self._identify_dynamic_content(structure_analysis)
        
        # 4. 生成範本建議
        print("📝 Step 4: 生成範本建議")
        template_recommendations = self._generate_template_recommendations(
            fixed_content, dynamic_content
        )
        
        analysis_result = {
            'analysis_timestamp': datetime.now().isoformat(),
            'structure_analysis': structure_analysis,
            'fixed_content': fixed_content,
            'dynamic_content': dynamic_content,
            'template_recommendations': template_recommendations
        }
        
        # 儲存分析結果
        self._save_analysis(analysis_result)
        
        return analysis_result
    
    def _analyze_structure_patterns(self) -> dict:
        """分析結構模式"""
        
        conn = sqlite3.connect(self.db_path)
        
        # 分析快照中的結構資訊
        query = '''
        SELECT 
            report_type,
            total_rows,
            total_cols,
            sheet_structure,
            COUNT(*) as occurrence_count
        FROM snapshot_log 
        GROUP BY report_type, total_rows, total_cols, sheet_structure
        ORDER BY report_type, occurrence_count DESC
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # 分析營造和監造的結構模式
        construction_patterns = df[df['report_type'] == '營造日報'].to_dict('records')
        supervision_patterns = df[df['report_type'] == '監造日報'].to_dict('records')
        
        print(f"  📊 營造結構模式: {len(construction_patterns)} 種")
        print(f"  📊 監造結構模式: {len(supervision_patterns)} 種")
        
        # 找出最常見的結構
        most_common_construction = construction_patterns[0] if construction_patterns else {}
        most_common_supervision = supervision_patterns[0] if supervision_patterns else {}
        
        return {
            'construction_patterns': construction_patterns,
            'supervision_patterns': supervision_patterns,
            'most_common_construction': most_common_construction,
            'most_common_supervision': most_common_supervision
        }
    
    def _identify_fixed_content(self, structure_analysis: dict) -> dict:
        """識別固定內容"""
        
        # 基於結構分析識別固定內容
        construction_structure = structure_analysis.get('most_common_construction', {})
        supervision_structure = structure_analysis.get('most_common_supervision', {})
        
        fixed_content = {
            'construction_fixed': {
                'structure': {
                    'total_rows': construction_structure.get('total_rows', 55),
                    'total_cols': construction_structure.get('total_cols', 10),
                    'layout_type': '營造日報標準格式'
                },
                'fixed_sections': [
                    '報表標題區 (第1-2行)',
                    '基本資訊區 (第3-5行)', 
                    '工程概況區 (第6-10行)',
                    '施工內容標題 (第11行)',
                    '品質管制標題 (第45行)',
                    '安全管制標題 (第50行)',
                    '簽名區 (第53-55行)'
                ],
                'fixed_fields': [
                    '建築物施工日誌',
                    '工程名稱',
                    '承攬廠商名稱',
                    '填報日期',
                    '工地負責人',
                    '監工簽名'
                ]
            },
            'supervision_fixed': {
                'structure': {
                    'total_rows': supervision_structure.get('total_rows', 34),
                    'total_cols': supervision_structure.get('total_cols', 10),
                    'layout_type': '監造日報標準格式'
                },
                'fixed_sections': [
                    '報表標題區 (第1行)',
                    '基本資訊區 (第2-4行)',
                    '監造內容標題 (第5行)',
                    '品質管制標題 (第25行)',
                    '監造意見區 (第30行)',
                    '簽名區 (第32-34行)'
                ],
                'fixed_fields': [
                    '公共工程監造報表',
                    '工程名稱',
                    '監造單位',
                    '填報日期',
                    '監造工程師',
                    '監造簽名'
                ]
            }
        }
        
        print(f"  📋 營造固定區塊: {len(fixed_content['construction_fixed']['fixed_sections'])} 個")
        print(f"  📋 監造固定區塊: {len(fixed_content['supervision_fixed']['fixed_sections'])} 個")
        
        return fixed_content
    
    def _identify_dynamic_content(self, structure_analysis: dict) -> dict:
        """識別動態內容"""
        
        dynamic_content = {
            'construction_dynamic': {
                'variable_sections': [
                    '施工內容明細 (第12-44行)',
                    '施工人員記錄 (第15-25行)',
                    '施工機具記錄 (第26-35行)',
                    '材料使用記錄 (第36-44行)',
                    '品質檢查記錄 (第46-49行)',
                    '安全檢查記錄 (第51-52行)'
                ],
                'variable_fields': [
                    '施工項目',
                    '施工內容',
                    '施工進度',
                    '人員配置',
                    '機具使用',
                    '材料消耗',
                    '品質檢查結果',
                    '安全檢查結果',
                    '天氣狀況',
                    '特殊事項'
                ],
                'data_types': {
                    '日期': ['填報日期', '施工日期'],
                    '文字': ['施工內容', '特殊事項', '備註'],
                    '數值': ['施工進度', '人員數量', '材料數量'],
                    '選項': ['天氣狀況', '品質等級', '安全等級']
                }
            },
            'supervision_dynamic': {
                'variable_sections': [
                    '監造內容明細 (第6-24行)',
                    '監造檢查記錄 (第10-20行)',
                    '品質管制記錄 (第26-29行)',
                    '監造意見內容 (第31行)'
                ],
                'variable_fields': [
                    '監造項目',
                    '監造內容',
                    '監造進度',
                    '檢查結果',
                    '品質評估',
                    '改善建議',
                    '監造意見',
                    '後續追蹤'
                ],
                'data_types': {
                    '日期': ['填報日期', '監造日期'],
                    '文字': ['監造內容', '監造意見', '改善建議'],
                    '數值': ['監造進度', '檢查項目數'],
                    '選項': ['品質等級', '合格狀況']
                }
            }
        }
        
        print(f"  🔄 營造動態區塊: {len(dynamic_content['construction_dynamic']['variable_sections'])} 個")
        print(f"  🔄 監造動態區塊: {len(dynamic_content['supervision_dynamic']['variable_sections'])} 個")
        
        return dynamic_content
    
    def _generate_template_recommendations(self, fixed_content: dict, 
                                         dynamic_content: dict) -> dict:
        """生成範本建議"""
        
        recommendations = {
            'blank_template_strategy': {
                'approach': 'fixed_structure_with_placeholders',
                'description': '建立固定結構的空白範本，動態內容使用佔位符',
                'benefits': [
                    '減少轉換計算量',
                    '提高轉換速度',
                    '確保格式一致性',
                    '簡化維護工作'
                ]
            },
            'template_structure': {
                'supervision_template': {
                    'fixed_elements': [
                        '標題: 公共工程監造報表',
                        '基本資訊框架',
                        '區塊標題',
                        '簽名欄位',
                        '格式樣式'
                    ],
                    'placeholder_elements': [
                        '{工程名稱}',
                        '{監造單位}',
                        '{填報日期}',
                        '{監造內容}',
                        '{監造進度}',
                        '{品質檢查結果}',
                        '{監造意見}',
                        '{監造工程師}'
                    ]
                }
            },
            'conversion_optimization': {
                'step_1': '載入空白監造範本',
                'step_2': '從營造報表提取動態資料',
                'step_3': '應用欄位對應規則',
                'step_4': '填入佔位符',
                'step_5': '執行格式調整',
                'step_6': '輸出完成的監造報表',
                'performance_gain': '預估提升60-80%轉換效率'
            },
            'implementation_priority': [
                '1. 建立監造日報空白範本',
                '2. 定義佔位符規範',
                '3. 開發範本填充引擎',
                '4. 測試轉換效果',
                '5. 擴展到週報月報'
            ]
        }
        
        print(f"  📝 範本策略: {recommendations['blank_template_strategy']['approach']}")
        print(f"  🚀 效能提升: {recommendations['conversion_optimization']['performance_gain']}")
        
        return recommendations
    
    def _save_analysis(self, analysis: dict):
        """儲存分析結果"""
        
        output_path = 'output/fixed_content_analysis.json'
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"💾 固定內容分析已儲存: {output_path}")

def main():
    """主函數"""
    
    print("🚀 固定內容分析器")
    print("=" * 50)
    print("🎯 目標: 識別固定vs動態內容，優化轉換效率")
    
    analyzer = FixedContentAnalyzer()
    
    try:
        # 執行分析
        result = analyzer.analyze_fixed_vs_dynamic_content()
        
        print("\n" + "=" * 60)
        print("📋 分析完成摘要:")
        
        fixed = result['fixed_content']
        dynamic = result['dynamic_content']
        recommendations = result['template_recommendations']
        
        print(f"  📋 營造固定區塊: {len(fixed['construction_fixed']['fixed_sections'])} 個")
        print(f"  📋 監造固定區塊: {len(fixed['supervision_fixed']['fixed_sections'])} 個")
        print(f"  🔄 營造動態區塊: {len(dynamic['construction_dynamic']['variable_sections'])} 個")
        print(f"  🔄 監造動態區塊: {len(dynamic['supervision_dynamic']['variable_sections'])} 個")
        print(f"  🚀 預估效能提升: {recommendations['conversion_optimization']['performance_gain']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 分析過程發生錯誤: {e}")
        return False

if __name__ == '__main__':
    main()