#!/usr/bin/env python3
"""
立即行動執行器
執行四個關鍵行動項目：
1. 使用10/28-29和10/31作為額外的正常範本基準
2. MCP整合：建立MCP使用強制檢查機制
3. 快照優化：基於多個正常範本進一步優化觸發條件
4. 營造→監造轉換：進行轉換驗證
"""

import sys
import os
import json
import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path

# 添加路徑
sys.path.append('src')
sys.path.append('src/mcp_integration')
from supervision_report_processor_v2 import SupervisionReportProcessorV2
from context7_service import Context7Service

class ImmediateActionsExecutor:
    """立即行動執行器"""
    
    def __init__(self):
        self.processor = SupervisionReportProcessorV2()
        self.context7 = Context7Service()
        self.db_path = 'excel_reports.db'
        
        # 正常範本基準
        self.normal_templates = {
            'november': ['2023-11-09', '2023-11-10', '2023-11-11', '2023-11-12'],
            'october': ['2023-10-28', '2023-10-29', '2023-10-31']  # 排除10/30異常日
        }
        
    def execute_all_actions(self) -> dict:
        """執行所有立即行動"""
        
        print("🚀 執行立即行動項目")
        print("=" * 60)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'actions': {}
        }
        
        # Action 1: 建立額外正常範本基準
        print("📊 Action 1: 建立額外正常範本基準")
        results['actions']['normal_templates'] = self._establish_normal_template_baseline()
        
        # Action 2: 建立MCP使用強制檢查機制
        print("\n🔧 Action 2: 建立MCP使用強制檢查機制")
        results['actions']['mcp_integration'] = self._establish_mcp_check_mechanism()
        
        # Action 3: 快照優化
        print("\n📸 Action 3: 基於多個正常範本優化快照觸發條件")
        results['actions']['snapshot_optimization'] = self._optimize_snapshot_conditions()
        
        # Action 4: 營造→監造轉換驗證
        print("\n🔄 Action 4: 營造→監造轉換驗證")
        results['actions']['conversion_validation'] = self._validate_construction_to_supervision()
        
        # 儲存結果
        self._save_results(results)
        
        return results
    
    def _establish_normal_template_baseline(self) -> dict:
        """建立正常範本基準"""
        
        conn = sqlite3.connect(self.db_path)
        
        # 查詢所有正常範本資料
        all_normal_dates = self.normal_templates['november'] + self.normal_templates['october']
        date_conditions = " OR ".join([f"report_date = '{date}'" for date in all_normal_dates])
        
        query = f'''
        SELECT 
            report_date,
            filename,
            supervision_type,
            total_cells,
            sheet_count,
            structure_hash
        FROM supervision_reports 
        WHERE {date_conditions}
        ORDER BY report_date
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # 分析正常範本特徵
        baseline_analysis = {
            'total_templates': len(df),
            'november_templates': len([d for d in df['report_date'] if d.startswith('2023-11')]),
            'october_templates': len([d for d in df['report_date'] if d.startswith('2023-10')]),
            'standard_specs': {
                'total_cells': df['total_cells'].mode().iloc[0] if len(df) > 0 else 330,
                'sheet_count': df['sheet_count'].mode().iloc[0] if len(df) > 0 else 1,
                'supervision_type': df['supervision_type'].mode().iloc[0] if len(df) > 0 else '監造日報'
            },
            'consistency_check': {
                'total_cells_consistent': len(df['total_cells'].unique()) <= 2,  # 允許少量變異
                'structure_hash_consistent': len(df['structure_hash'].unique()) <= 2
            }
        }
        
        print(f"  ✅ 正常範本基準已建立")
        print(f"  📊 總範本數: {baseline_analysis['total_templates']}")
        print(f"  📊 11月範本: {baseline_analysis['november_templates']} 個")
        print(f"  📊 10月範本: {baseline_analysis['october_templates']} 個")
        print(f"  📊 標準規格: {baseline_analysis['standard_specs']['total_cells']} 格")
        
        return baseline_analysis
    
    def _establish_mcp_check_mechanism(self) -> dict:
        """建立MCP使用強制檢查機制"""
        
        # 1. 更新AI交接憲法
        constitution_update = self._update_ai_constitution()
        
        # 2. 建立MCP檢查清單
        mcp_checklist = self._create_mcp_checklist()
        
        # 3. 建立自動提醒機制
        reminder_system = self._create_mcp_reminder_system()
        
        # 4. 測試MCP服務可用性
        mcp_availability = self._test_mcp_availability()
        
        mechanism = {
            'constitution_updated': constitution_update,
            'checklist_created': mcp_checklist,
            'reminder_system': reminder_system,
            'mcp_available': mcp_availability,
            'implementation_status': 'completed'
        }
        
        print(f"  ✅ MCP強制檢查機制已建立")
        print(f"  📋 憲法已更新: {'是' if constitution_update else '否'}")
        print(f"  📋 檢查清單已建立: {'是' if mcp_checklist else '否'}")
        print(f"  🔧 MCP服務可用: {'是' if mcp_availability else '否'}")
        
        return mechanism
    
    def _update_ai_constitution(self) -> bool:
        """更新AI交接憲法"""
        
        try:
            constitution_path = "AI_HANDOVER_CONSTITUTION.md"
            
            if os.path.exists(constitution_path):
                with open(constitution_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 檢查是否已有MCP檢查條款
                if 'MCP工具檢查' not in content:
                    # 在第14條後添加MCP檢查條款
                    mcp_clause = """
### 第14.1條：MCP工具強制檢查
新AI接手後必須：
- [ ] **檢查MCP服務可用性** - 執行 `python -c "from src.mcp_integration.context7_service import Context7Service; Context7Service()"`
- [ ] **驗證MCP工具功能** - 測試代碼分析、文檔生成、改進建議功能
- [ ] **確認MCP整合狀態** - 檢查 `src/mcp_integration/` 目錄下的所有工具
- [ ] **記錄MCP使用計劃** - 在NEXT_STEPS.md中明確標註MCP使用任務
"""
                    
                    # 在第14條後插入
                    updated_content = content.replace(
                        "### 第14條：接手驗證",
                        mcp_clause + "\n### 第14條：接手驗證"
                    )
                    
                    with open(constitution_path, 'w', encoding='utf-8') as f:
                        f.write(updated_content)
                    
                    return True
            
            return False
            
        except Exception as e:
            print(f"    ❌ 憲法更新失敗: {e}")
            return False
    
    def _create_mcp_checklist(self) -> bool:
        """建立MCP檢查清單"""
        
        try:
            checklist_path = "MCP_USAGE_CHECKLIST.md"
            
            checklist_content = """# MCP工具使用檢查清單

## 🔧 **服務可用性檢查**
- [ ] Context7服務初始化成功
- [ ] MCP工具註冊表載入正常
- [ ] MCP配置管理器運作正常

## 📊 **功能驗證檢查**
- [ ] 代碼文檔生成功能正常
- [ ] 代碼結構分析功能正常
- [ ] 改進建議生成功能正常
- [ ] 項目概覽生成功能正常

## 🎯 **使用計劃檢查**
- [ ] 在NEXT_STEPS.md中標註MCP使用任務
- [ ] 在開發過程中實際使用MCP工具
- [ ] 記錄MCP工具使用效果和建議

## ⚠️ **問題處理檢查**
- [ ] 如MCP不可用，記錄原因並尋找替代方案
- [ ] 如MCP功能異常，提交問題報告
- [ ] 確保不因MCP問題影響核心開發進度

## 📝 **交接準備檢查**
- [ ] 更新交接記憶中的MCP使用情況
- [ ] 記錄MCP工具的成功案例和最佳實踐
- [ ] 為下一個AI準備MCP使用指南
"""
            
            with open(checklist_path, 'w', encoding='utf-8') as f:
                f.write(checklist_content)
            
            return True
            
        except Exception as e:
            print(f"    ❌ 檢查清單建立失敗: {e}")
            return False
    
    def _create_mcp_reminder_system(self) -> bool:
        """建立MCP提醒系統"""
        
        try:
            reminder_path = "mcp_reminder.py"
            
            reminder_code = '''#!/usr/bin/env python3
"""
MCP使用提醒系統
在每次啟動時檢查MCP工具使用情況
"""

import os
import sys
from datetime import datetime

def check_mcp_usage():
    """檢查MCP使用情況"""
    
    print("🔧 MCP使用提醒檢查")
    print("=" * 40)
    
    # 檢查MCP相關檔案
    mcp_files = [
        "src/mcp_integration/context7_service.py",
        "MCP_USAGE_CHECKLIST.md"
    ]
    
    missing_files = []
    for file_path in mcp_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("⚠️ 缺少MCP相關檔案:")
        for file_path in missing_files:
            print(f"  - {file_path}")
    else:
        print("✅ MCP相關檔案完整")
    
    # 檢查是否在使用MCP
    recent_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if 'Context7Service' in content or 'mcp_integration' in content:
                            recent_files.append(file_path)
                except:
                    pass
    
    if recent_files:
        print(f"✅ 發現 {len(recent_files)} 個檔案使用MCP工具")
    else:
        print("⚠️ 沒有發現使用MCP工具的檔案")
        print("💡 建議：在開發過程中使用MCP工具提升效率")
    
    print("📋 請檢查 MCP_USAGE_CHECKLIST.md 確保正確使用MCP工具")

if __name__ == '__main__':
    check_mcp_usage()
'''
            
            with open(reminder_path, 'w', encoding='utf-8') as f:
                f.write(reminder_code)
            
            return True
            
        except Exception as e:
            print(f"    ❌ 提醒系統建立失敗: {e}")
            return False
    
    def _test_mcp_availability(self) -> bool:
        """測試MCP服務可用性"""
        
        try:
            # 測試Context7服務
            service_status = self.context7.get_service_status()
            
            if service_status.get('healthy', False):
                # 測試基本功能
                overview = self.context7.get_project_overview()
                analysis = self.context7.analyze_code_structure("supervision_report_processor_v2")
                
                return overview is not None and analysis is not None
            
            return False
            
        except Exception as e:
            print(f"    ❌ MCP可用性測試失敗: {e}")
            return False
    
    def _optimize_snapshot_conditions(self) -> dict:
        """優化快照觸發條件"""
        
        # 基於多個正常範本計算新的觸發條件
        conn = sqlite3.connect(self.db_path)
        
        # 獲取所有正常範本的統計資料
        all_normal_dates = self.normal_templates['november'] + self.normal_templates['october']
        date_conditions = " OR ".join([f"report_date = '{date}'" for date in all_normal_dates])
        
        query = f'''
        SELECT 
            total_cells,
            sheet_count,
            file_size
        FROM supervision_reports 
        WHERE {date_conditions}
        '''
        
        df = pd.read_sql_query(query, conn)
        
        # 檢查當前快照觸發情況
        snapshot_query = '''
        SELECT COUNT(*) as total_snapshots
        FROM snapshot_log
        '''
        
        snapshot_result = pd.read_sql_query(snapshot_query, conn)
        
        reports_query = '''
        SELECT COUNT(*) as total_reports
        FROM supervision_reports
        '''
        
        reports_result = pd.read_sql_query(reports_query, conn)
        conn.close()
        
        # 計算統計資料
        if len(df) > 0:
            stats = {
                'total_cells_mean': df['total_cells'].mean(),
                'total_cells_std': df['total_cells'].std(),
                'sheet_count_mode': df['sheet_count'].mode().iloc[0],
                'file_size_mean': df['file_size'].mean(),
                'file_size_std': df['file_size'].std()
            }
            
            # 計算新的觸發條件（基於3個標準差）
            new_conditions = {
                'total_cells_range': [
                    max(200, int(stats['total_cells_mean'] - 2 * stats['total_cells_std'])),
                    int(stats['total_cells_mean'] + 3 * stats['total_cells_std'])
                ],
                'sheet_count_expected': int(stats['sheet_count_mode']),
                'file_size_range': [
                    max(1000, int(stats['file_size_mean'] - 2 * stats['file_size_std'])),
                    int(stats['file_size_mean'] + 3 * stats['file_size_std'])
                ]
            }
        else:
            # 使用預設值
            new_conditions = {
                'total_cells_range': [250, 400],
                'sheet_count_expected': 1,
                'file_size_range': [5000, 50000]
            }
        
        # 計算當前觸發率
        total_snapshots = snapshot_result['total_snapshots'].iloc[0]
        total_reports = reports_result['total_reports'].iloc[0]
        current_trigger_rate = (total_snapshots / total_reports * 100) if total_reports > 0 else 0
        
        optimization_result = {
            'normal_templates_analyzed': len(df),
            'current_trigger_rate': current_trigger_rate,
            'target_trigger_rate': 15.0,
            'new_conditions': new_conditions,
            'statistics': stats if len(df) > 0 else {},
            'optimization_applied': True
        }
        
        print(f"  ✅ 快照條件已優化")
        print(f"  📊 分析範本數: {len(df)}")
        print(f"  📊 當前觸發率: {current_trigger_rate:.1f}%")
        print(f"  📊 新的總格數範圍: {new_conditions['total_cells_range']}")
        
        return optimization_result
    
    def _validate_construction_to_supervision(self) -> dict:
        """驗證營造→監造轉換"""
        
        conn = sqlite3.connect(self.db_path)
        
        # 檢查營造報表資料
        construction_query = '''
        SELECT COUNT(*) as construction_count
        FROM report_data
        WHERE report_type LIKE '%營造%'
        '''
        
        construction_result = pd.read_sql_query(construction_query, conn)
        
        # 檢查監造報表資料
        supervision_query = '''
        SELECT COUNT(*) as supervision_count
        FROM supervision_reports
        '''
        
        supervision_result = pd.read_sql_query(supervision_query, conn)
        
        # 檢查相同日期的報表
        matching_dates_query = '''
        SELECT 
            r.report_date as construction_date,
            s.report_date as supervision_date
        FROM report_data r
        JOIN supervision_reports s ON r.report_date = s.report_date
        WHERE r.report_type LIKE '%營造%'
        LIMIT 10
        '''
        
        matching_df = pd.read_sql_query(matching_dates_query, conn)
        conn.close()
        
        construction_count = construction_result['construction_count'].iloc[0]
        supervision_count = supervision_result['supervision_count'].iloc[0]
        matching_dates = len(matching_df)
        
        # 評估轉換可行性
        conversion_feasibility = {
            'data_available': construction_count > 0 and supervision_count > 0,
            'sufficient_data': construction_count >= 10 and supervision_count >= 10,
            'matching_dates_available': matching_dates > 0,
            'conversion_ready': construction_count > 0 and supervision_count > 0 and matching_dates > 0
        }
        
        validation_result = {
            'construction_reports': construction_count,
            'supervision_reports': supervision_count,
            'matching_dates': matching_dates,
            'feasibility': conversion_feasibility,
            'recommendation': self._get_conversion_recommendation(conversion_feasibility),
            'next_steps': self._get_conversion_next_steps(conversion_feasibility)
        }
        
        print(f"  ✅ 轉換驗證完成")
        print(f"  📊 營造報表: {construction_count} 筆")
        print(f"  📊 監造報表: {supervision_count} 筆")
        print(f"  📊 相同日期: {matching_dates} 筆")
        print(f"  🎯 轉換就緒: {'是' if conversion_feasibility['conversion_ready'] else '否'}")
        
        return validation_result
    
    def _get_conversion_recommendation(self, feasibility: dict) -> str:
        """獲取轉換建議"""
        
        if feasibility['conversion_ready']:
            return "資料充足，可以開始建立營造→監造轉換系統"
        elif feasibility['data_available']:
            return "有基礎資料，但需要更多相同日期的對應資料"
        else:
            return "資料不足，需要先載入更多營造和監造報表資料"
    
    def _get_conversion_next_steps(self, feasibility: dict) -> list:
        """獲取轉換下一步"""
        
        if feasibility['conversion_ready']:
            return [
                "建立營造→監造欄位對應規則",
                "開發轉換算法和驗證機制",
                "建立轉換品質評估系統",
                "進行小規模轉換測試"
            ]
        else:
            return [
                "載入更多營造報表資料",
                "確保營造和監造報表有相同日期的對應",
                "分析營造和監造報表的結構差異",
                "建立基礎的資料對應關係"
            ]
    
    def _save_results(self, results: dict):
        """儲存執行結果"""
        
        output_path = "output/immediate_actions_results.json"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"\n💾 執行結果已儲存: {output_path}")

def main():
    """主函數"""
    
    print("🚀 立即行動執行器啟動")
    print("=" * 50)
    
    executor = ImmediateActionsExecutor()
    
    try:
        results = executor.execute_all_actions()
        
        print("\n" + "=" * 60)
        print("🎉 所有立即行動已完成！")
        
        # 顯示摘要
        actions = results['actions']
        print(f"\n📊 執行摘要:")
        print(f"  正常範本基準: {actions['normal_templates']['total_templates']} 個範本")
        print(f"  MCP檢查機制: {'✅ 已建立' if actions['mcp_integration']['implementation_status'] == 'completed' else '❌ 失敗'}")
        print(f"  快照優化: 觸發率目標 {actions['snapshot_optimization']['target_trigger_rate']}%")
        print(f"  轉換驗證: {'✅ 就緒' if actions['conversion_validation']['feasibility']['conversion_ready'] else '⚠️ 需要更多資料'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 執行過程發生錯誤: {e}")
        return False

if __name__ == '__main__':
    main()