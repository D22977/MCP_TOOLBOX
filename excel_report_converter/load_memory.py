#!/usr/bin/env python3
"""
AI交接記憶載入器 - 讓新接手的AI快速上手
按照AI交接憲法第14條：新AI接手後必須執行此腳本
整合標準檢查流程，確保不遺漏最新更新
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime

# 整合標準檢查流程
try:
    from check_recent_updates import StandardUpdateChecker
    STANDARD_CHECKER_AVAILABLE = True
except ImportError:
    STANDARD_CHECKER_AVAILABLE = False
    print("⚠️ 標準檢查器不可用，將使用基本檢查")

def load_handover_memory():
    """載入交接記憶，讓新AI快速上手"""
    
    print("🧠 AI交接記憶載入器 - 增強版")
    print("=" * 60)
    print("📜 按照AI交接憲法第14條執行接手程序")
    print("🔧 整合標準檢查流程，確保不遺漏最新更新")
    print()
    
    # 第零步：執行標準更新檢查 (最重要)
    print("🕐 第零步：執行標準更新檢查 (檔案時間戳記檢查)")
    recent_updates = perform_standard_update_check()
    
    # 第一步：檢查憲法合規性
    print("\n🏛️ 第一步：檢查AI交接憲法合規性")
    constitution_compliance = check_constitution_compliance()
    
    if not constitution_compliance:
        print("❌ 憲法合規性檢查失敗，請先修正問題")
        return False
    
    # 第二步：載入交接狀態
    print("\n📊 第二步：載入交接狀態")
    handover_status = load_handover_status()
    
    # 第三步：載入技術記憶
    print("\n🧠 第三步：載入技術記憶")
    technical_memory = load_technical_memory()
    
    # 第四步：載入執行計劃
    print("\n📝 第四步：載入執行計劃")
    execution_plan = load_execution_plan()
    
    # 第五步：驗證系統狀態
    print("\n🔍 第五步：驗證系統狀態")
    system_status = verify_system_status()
    
    # 第六步：生成接手報告
    print("\n📋 第六步：生成接手報告")
    handover_report = generate_handover_report(
        handover_status, technical_memory, execution_plan, system_status, recent_updates
    )
    
    # 第七步：更新記憶系統
    print("\n💾 第七步：更新記憶系統")
    update_memory_system(handover_report)
    
    print("\n🎯 交接完成！新AI已準備就緒")
    return True

def perform_standard_update_check():
    """執行標準更新檢查"""
    
    if STANDARD_CHECKER_AVAILABLE:
        print("  🔧 使用標準檢查器進行全面檢查...")
        checker = StandardUpdateChecker()
        results = checker.run_comprehensive_check()
        
        # 提取關鍵資訊
        recent_files = results.get('recent_files', [])
        critical_updates = [f for f in recent_files if f.get('is_critical', False)]
        
        print(f"\n  📊 標準檢查結果摘要:")
        print(f"    最近更新檔案: {len(recent_files)} 個")
        print(f"    關鍵檔案更新: {len(critical_updates)} 個")
        print(f"    時間不一致: {'是' if results.get('time_inconsistency') else '否'}")
        
        if critical_updates:
            print(f"  🚨 關鍵更新警告:")
            for file_info in critical_updates[:3]:
                # 處理不同的時間格式
                modified_time = file_info['modified']
                if isinstance(modified_time, str):
                    modified_dt = datetime.fromisoformat(modified_time)
                else:
                    modified_dt = modified_time
                hours_ago = (datetime.now() - modified_dt).total_seconds() / 3600
                print(f"    ⭐ {file_info['path']} ({hours_ago:.1f}小時前)")
        
        return results
    else:
        print("  ⚠️ 標準檢查器不可用，執行基本檢查...")
        return perform_basic_update_check()

def perform_basic_update_check():
    """基本更新檢查（當標準檢查器不可用時）"""
    
    from datetime import timedelta
    
    critical_files = [
        "handover/HANDOVER_MEMORY.md",
        "handover/NEXT_STEPS.md", 
        "PROJECT_PROGRESS_LOG.md",
        "excel_reports.db"
    ]
    
    recent_updates = []
    cutoff_time = datetime.now() - timedelta(hours=48)
    
    print("  📁 檢查關鍵檔案更新時間...")
    for file_path in critical_files:
        if os.path.exists(file_path):
            mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
            if mtime > cutoff_time:
                hours_ago = (datetime.now() - mtime).total_seconds() / 3600
                print(f"    🔥 {file_path} ({hours_ago:.1f}小時前)")
                recent_updates.append({
                    'path': file_path,
                    'modified': mtime.isoformat(),
                    'is_critical': True
                })
            else:
                days_ago = (datetime.now() - mtime).total_seconds() / (3600 * 24)
                print(f"    ⚪ {file_path} ({days_ago:.1f}天前)")
        else:
            print(f"    ❌ {file_path} (不存在)")
    
    return {
        'recent_files': recent_updates,
        'time_inconsistency': False,
        'summary': {'total_recent_files': len(recent_updates)}
    }

def check_constitution_compliance():
    """檢查憲法合規性"""
    
    required_files = [
        "AI_HANDOVER_CONSTITUTION.md",
        "handover/HANDOVER_MEMORY.md",
        "PROJECT_TOOLS_INVENTORY.md", 
        "handover/NEXT_STEPS.md",
        "handover/HANDOVER_STATUS.json"
    ]
    
    required_dirs = [
        "handover/", "templates/", "tests/", "debug/", "docs/", "legacy/"
    ]
    
    compliance_score = 0
    total_requirements = len(required_files) + len(required_dirs)
    
    print("  📋 檢查必要檔案...")
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"    ✅ {file_path}")
            compliance_score += 1
        else:
            print(f"    ❌ {file_path} (缺失)")
    
    print("  📁 檢查目錄結構...")
    for dir_path in required_dirs:
        if os.path.exists(dir_path):
            print(f"    ✅ {dir_path}")
            compliance_score += 1
        else:
            print(f"    ❌ {dir_path} (缺失)")
    
    compliance_rate = (compliance_score / total_requirements) * 100
    print(f"  📊 憲法合規率: {compliance_rate:.1f}%")
    
    return compliance_rate >= 80

def load_handover_status():
    """載入交接狀態"""
    
    status_file = "handover/HANDOVER_STATUS.json"
    
    if not os.path.exists(status_file):
        print(f"  ❌ 交接狀態檔案不存在: {status_file}")
        return {}
    
    try:
        with open(status_file, 'r', encoding='utf-8') as f:
            status = json.load(f)
        
        print(f"  📊 交接版本: {status.get('handover_version', 'Unknown')}")
        print(f"  📅 交接日期: {status.get('handover_date', 'Unknown')}")
        print(f"  📈 完成度: {status.get('completion_percentage', 0)}%")
        print(f"  🏛️ 憲法合規: {'是' if status.get('constitution_compliance') else '否'}")
        print(f"  🚀 準備就緒: {'是' if status.get('next_ai_ready') else '否'}")
        
        critical_issues = status.get('critical_issues', [])
        if critical_issues:
            print(f"  🚨 關鍵問題: {len(critical_issues)} 個")
            for issue in critical_issues:
                print(f"    - {issue}")
        else:
            print(f"  ✅ 無關鍵問題")
        
        return status
        
    except Exception as e:
        print(f"  ❌ 載入交接狀態失敗: {str(e)}")
        return {}

def load_technical_memory():
    """載入技術記憶"""
    
    memory_file = "handover/HANDOVER_MEMORY.md"
    
    if not os.path.exists(memory_file):
        print(f"  ❌ 技術記憶檔案不存在: {memory_file}")
        return {}
    
    try:
        with open(memory_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取關鍵資訊
        memory = {
            'file_size': len(content),
            'sections': content.count('##'),
            'has_core_understanding': '核心任務理解' in content,
            'has_completion_status': '完成狀態' in content,
            'has_technical_details': '技術細節' in content,
            'has_next_priorities': '下一步優先級' in content,
            'has_ai_suggestions': '給下一個AI的建議' in content
        }
        
        print(f"  📄 記憶檔案大小: {memory['file_size']} 字元")
        print(f"  📋 章節數量: {memory['sections']} 個")
        print(f"  🎯 核心理解: {'✅' if memory['has_core_understanding'] else '❌'}")
        print(f"  📊 完成狀態: {'✅' if memory['has_completion_status'] else '❌'}")
        print(f"  🔧 技術細節: {'✅' if memory['has_technical_details'] else '❌'}")
        print(f"  📝 執行計劃: {'✅' if memory['has_next_priorities'] else '❌'}")
        print(f"  💡 AI建議: {'✅' if memory['has_ai_suggestions'] else '❌'}")
        
        return memory
        
    except Exception as e:
        print(f"  ❌ 載入技術記憶失敗: {str(e)}")
        return {}

def load_execution_plan():
    """載入執行計劃"""
    
    plan_file = "handover/NEXT_STEPS.md"
    
    if not os.path.exists(plan_file):
        print(f"  ❌ 執行計劃檔案不存在: {plan_file}")
        return {}
    
    try:
        with open(plan_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取優先級資訊
        plan = {
            'has_priority_1': 'Priority 1' in content,
            'has_priority_2': 'Priority 2' in content,
            'has_priority_3': 'Priority 3' in content,
            'has_technical_path': '技術實現路徑' in content,
            'has_success_metrics': '成功指標' in content,
            'has_known_issues': '注意事項' in content
        }
        
        print(f"  🎯 Priority 1: {'✅' if plan['has_priority_1'] else '❌'}")
        print(f"  🎯 Priority 2: {'✅' if plan['has_priority_2'] else '❌'}")
        print(f"  🎯 Priority 3: {'✅' if plan['has_priority_3'] else '❌'}")
        print(f"  🔧 技術路徑: {'✅' if plan['has_technical_path'] else '❌'}")
        print(f"  📊 成功指標: {'✅' if plan['has_success_metrics'] else '❌'}")
        print(f"  ⚠️ 注意事項: {'✅' if plan['has_known_issues'] else '❌'}")
        
        return plan
        
    except Exception as e:
        print(f"  ❌ 載入執行計劃失敗: {str(e)}")
        return {}

def verify_system_status():
    """驗證系統狀態"""
    
    # 檢查核心檔案
    core_files = [
        "src/supervision_report_processor_v2.py",
        "templates/six_report_templates.json",
        "excel_reports.db"
    ]
    
    # 檢查測試工具
    test_files = [
        "tests/test_improved_snapshot.py",
        "tests/test_enhanced_detection.py"
    ]
    
    # 檢查調試工具
    debug_files = [
        "debug/debug_snapshot_creation.py",
        "verify_anomaly_date.py"
    ]
    
    status = {
        'core_files_present': 0,
        'test_files_present': 0,
        'debug_files_present': 0,
        'database_exists': os.path.exists("excel_reports.db"),
        'templates_exist': os.path.exists("templates/")
    }
    
    print("  🔧 核心檔案:")
    for file_path in core_files:
        if os.path.exists(file_path):
            print(f"    ✅ {file_path}")
            status['core_files_present'] += 1
        else:
            print(f"    ❌ {file_path}")
    
    print("  🧪 測試工具:")
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"    ✅ {file_path}")
            status['test_files_present'] += 1
        else:
            print(f"    ❌ {file_path}")
    
    print("  🐛 調試工具:")
    for file_path in debug_files:
        if os.path.exists(file_path):
            print(f"    ✅ {file_path}")
            status['debug_files_present'] += 1
        else:
            print(f"    ❌ {file_path}")
    
    print(f"  💾 資料庫: {'✅' if status['database_exists'] else '❌'}")
    print(f"  📋 範本庫: {'✅' if status['templates_exist'] else '❌'}")
    
    return status

def generate_handover_report(handover_status, technical_memory, execution_plan, system_status, recent_updates=None):
    """生成接手報告"""
    
    # 整合最新更新資訊
    recent_files_count = len(recent_updates.get('recent_files', [])) if recent_updates else 0
    critical_updates_count = len([f for f in recent_updates.get('recent_files', []) if f.get('is_critical', False)]) if recent_updates else 0
    
    report = {
        'handover_timestamp': datetime.now().isoformat(),
        'ai_ready': True,
        'handover_version': handover_status.get('handover_version', 'Unknown'),
        'completion_percentage': handover_status.get('completion_percentage', 0),
        'memory_completeness': sum(technical_memory.values()) / len(technical_memory) if technical_memory else 0,
        'plan_completeness': sum(execution_plan.values()) / len(execution_plan) if execution_plan else 0,
        'system_readiness': (
            system_status.get('core_files_present', 0) + 
            system_status.get('test_files_present', 0) + 
            system_status.get('debug_files_present', 0)
        ) / 7,  # 總共7個檔案
        'recent_updates_count': recent_files_count,
        'critical_updates_count': critical_updates_count,
        'time_inconsistency_detected': recent_updates.get('time_inconsistency', False) if recent_updates else False,
        'next_action': 'Priority 1: 微調快照條件',
        'estimated_completion_time': '1-2天'
    }
    
    print(f"  📊 交接版本: {report['handover_version']}")
    print(f"  📈 專案完成度: {report['completion_percentage']}%")
    print(f"  🧠 記憶完整度: {report['memory_completeness']:.1%}")
    print(f"  📝 計劃完整度: {report['plan_completeness']:.1%}")
    print(f"  🔧 系統就緒度: {report['system_readiness']:.1%}")
    print(f"  📁 最近更新: {report['recent_updates_count']} 個檔案")
    print(f"  🚨 關鍵更新: {report['critical_updates_count']} 個檔案")
    print(f"  ⚠️ 時間不一致: {'是' if report['time_inconsistency_detected'] else '否'}")
    print(f"  🎯 下一步行動: {report['next_action']}")
    print(f"  ⏱️ 預期完成: {report['estimated_completion_time']}")
    
    # 如果有關鍵更新，提供額外警告
    if report['critical_updates_count'] > 0:
        print(f"  🚨 警告: 發現 {report['critical_updates_count']} 個關鍵檔案更新")
        print(f"      建議優先檢查這些檔案的最新內容")
    
    # 儲存接手報告
    with open("handover/AI_TAKEOVER_REPORT.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"  💾 接手報告已儲存: handover/AI_TAKEOVER_REPORT.json")
    
    return report

def update_memory_system(handover_report):
    """更新記憶系統"""
    
    try:
        # 嘗試使用MCP記憶系統
        sys.path.append('MCP_Toolbox')
        from core.unified_memory_startup import UnifiedMemoryStartup
        
        memory_startup = UnifiedMemoryStartup()
        if memory_startup.initialize_memory_system():
            memory_system = memory_startup.memory_system
            
            # 添加交接記憶
            memory_system.store_memory(
                content=f"AI交接完成V{handover_report['handover_version']}：專案完成度{handover_report['completion_percentage']}%，下一步{handover_report['next_action']}",
                memory_type="ai_handover_complete",
                importance="critical",
                tags=["handover", "v3.0", "ready_to_work"]
            )
            
            print("  ✅ MCP記憶系統已更新")
        else:
            print("  ⚠️ MCP記憶系統不可用，使用本地記憶")
            create_local_memory_update(handover_report)
            
    except ImportError:
        print("  ⚠️ MCP記憶系統不可用，使用本地記憶")
        create_local_memory_update(handover_report)

def create_local_memory_update(handover_report):
    """創建本地記憶更新"""
    
    memory_update = {
        "ai_takeover_timestamp": handover_report['handover_timestamp'],
        "handover_version": handover_report['handover_version'],
        "system_ready": True,
        "next_ai_instructions": {
            "immediate_action": handover_report['next_action'],
            "key_files_to_read": [
                "handover/HANDOVER_MEMORY.md",
                "handover/NEXT_STEPS.md",
                "AI_HANDOVER_CONSTITUTION.md"
            ],
            "first_task": "執行 tests/test_improved_snapshot.py 驗證快照功能",
            "success_criteria": "快照觸發率降到15%以下"
        }
    }
    
    os.makedirs("MCP_Toolbox/data", exist_ok=True)
    with open("MCP_Toolbox/data/ai_takeover_memory.json", 'w', encoding='utf-8') as f:
        json.dump(memory_update, f, ensure_ascii=False, indent=2)
    
    print("  💾 本地記憶更新已儲存")

def main():
    """主函數"""
    print("🚀 歡迎新的AI助手！")
    print("📜 根據AI交接憲法，您需要執行此腳本來快速上手")
    print()
    
    success = load_handover_memory()
    
    if success:
        print("\n🎉 恭喜！您已成功接手專案")
        print("📋 請按照以下順序開始工作：")
        print("  1. 閱讀 handover/HANDOVER_MEMORY.md")
        print("  2. 查看 handover/NEXT_STEPS.md")
        print("  3. 執行 tests/test_improved_snapshot.py")
        print("  4. 開始 Priority 1: 微調快照條件")
        print()
        print("🏛️ 記住：遵循AI交接憲法，為下一個AI做好交接準備！")
    else:
        print("\n❌ 交接失敗，請檢查問題後重新執行")

if __name__ == '__main__':
    main()