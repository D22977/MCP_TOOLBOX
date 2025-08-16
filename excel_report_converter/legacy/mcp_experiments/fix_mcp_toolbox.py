#!/usr/bin/env python3
"""
修復MCP工具箱
檢查實際存在的工具並更新註冊表
"""

import os
import json
from datetime import datetime
from pathlib import Path

def fix_mcp_toolbox():
    """修復MCP工具箱註冊表"""
    
    print("🔧 修復MCP工具箱")
    print("=" * 50)
    
    # 1. 掃描實際存在的工具
    print("📊 Step 1: 掃描實際存在的工具")
    actual_tools = scan_actual_tools()
    
    # 2. 更新工具註冊表
    print("📝 Step 2: 更新工具註冊表")
    updated_registry = update_tools_registry(actual_tools)
    
    # 3. 儲存修復後的註冊表
    print("💾 Step 3: 儲存修復後的註冊表")
    save_updated_registry(updated_registry)
    
    # 4. 驗證修復結果
    print("✅ Step 4: 驗證修復結果")
    verify_fix_results()
    
    return updated_registry

def scan_actual_tools():
    """掃描實際存在的工具"""
    
    actual_tools = []
    
    # 定義要掃描的目錄和檔案模式
    scan_patterns = [
        # 核心處理工具
        {
            'path': 'src/supervision_report_processor_v2.py',
            'name': '監造/營造報表處理器 V2',
            'category': 'excel_processing',
            'description': '統一處理監造和營造報表，支援多工作表結構'
        },
        {
            'path': 'src/input_layer/enhanced_excel_parser.py',
            'name': '增強版Excel解析器',
            'category': 'excel_processing',
            'description': '高級Excel檔案解析和分析工具'
        },
        {
            'path': 'src/database/database_manager.py',
            'name': '資料庫管理器',
            'category': 'data_analysis',
            'description': '統一的資料庫操作和管理工具'
        },
        # 分析工具
        {
            'path': 'date_comparison_analyzer.py',
            'name': '日期比對分析器',
            'category': 'data_analysis',
            'description': '監造與營造報表日期比對分析工具'
        },
        {
            'path': 'comprehensive_data_analysis.py',
            'name': '綜合資料分析器',
            'category': 'data_analysis',
            'description': '全面的資料分析和報告生成工具'
        },
        # 新增工具
        {
            'path': 'fixed_content_analyzer.py',
            'name': '固定內容分析器',
            'category': 'template_analysis',
            'description': '分析固定vs動態內容，識別範本化機會'
        },
        {
            'path': 'anomaly_template_strategy_analysis.py',
            'name': '異常範本策略分析器',
            'category': 'strategy_analysis',
            'description': '異常範本處理策略分析和建議'
        },
        # MCP整合工具
        {
            'path': 'src/mcp_integration/context7_service.py',
            'name': 'Context7 MCP整合服務',
            'category': 'mcp_integration',
            'description': 'Context7與MCP工具箱的整合服務'
        },
        {
            'path': '../memory_cleanup_tool.py',
            'name': '記憶清理工具',
            'category': 'memory_management',
            'description': 'MCP記憶系統清理和管理工具'
        }
    ]
    
    for tool_info in scan_patterns:
        full_path = tool_info['path']
        
        # 處理相對路徑
        if full_path.startswith('../'):
            check_path = full_path[3:]  # 移除 '../'
        else:
            check_path = full_path
        
        if os.path.exists(check_path):
            print(f"  ✅ 找到工具: {tool_info['name']} - {full_path}")
            
            # 生成工具ID
            tool_id = tool_info['name'].lower().replace(' ', '_').replace('/', '_')
            
            actual_tool = {
                'id': tool_id,
                'name': tool_info['name'],
                'description': tool_info['description'],
                'path': full_path,
                'category': tool_info['category'],
                'status': 'active',
                'verified': True,
                'last_verified': datetime.now().isoformat(),
                'features': get_tool_features(check_path, tool_info['category'])
            }
            
            actual_tools.append(actual_tool)
        else:
            print(f"  ❌ 工具不存在: {tool_info['name']} - {full_path}")
    
    print(f"\n📊 掃描結果: 找到 {len(actual_tools)} 個實際可用工具")
    return actual_tools

def get_tool_features(file_path, category):
    """根據檔案內容和類別推斷工具功能"""
    
    features = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 根據內容關鍵字推斷功能
        if 'pandas' in content.lower():
            features.append('Pandas資料處理')
        if 'openpyxl' in content.lower():
            features.append('Excel讀寫操作')
        if 'sqlite' in content.lower():
            features.append('SQLite資料庫操作')
        if 'class' in content and 'def' in content:
            features.append('物件導向設計')
        if 'json' in content.lower():
            features.append('JSON資料處理')
        
        # 根據類別添加預設功能
        category_features = {
            'excel_processing': ['Excel檔案處理', '多工作表支援'],
            'data_analysis': ['資料分析', '報告生成'],
            'template_analysis': ['範本分析', '結構識別'],
            'strategy_analysis': ['策略分析', '決策支援'],
            'mcp_integration': ['MCP整合', '服務包裝'],
            'memory_management': ['記憶管理', '清理優化']
        }
        
        if category in category_features:
            features.extend(category_features[category])
        
    except Exception as e:
        print(f"    ⚠️ 無法分析檔案內容: {e}")
        features = ['基本功能']
    
    return list(set(features))  # 去重

def update_tools_registry(actual_tools):
    """更新工具註冊表"""
    
    # 載入現有註冊表
    registry_path = 'MCP_Toolbox/data/project_tools_registry.json'
    
    if os.path.exists(registry_path):
        with open(registry_path, 'r', encoding='utf-8') as f:
            registry = json.load(f)
        print(f"  📋 載入現有註冊表: {len(registry.get('tools', []))} 個工具")
    else:
        print("  📋 建立新的註冊表")
        registry = {
            'version': '2.1.0',
            'created': datetime.now().isoformat(),
            'tools': [],
            'projects': {},
            'categories': []
        }
    
    # 更新工具清單
    registry['tools'] = actual_tools
    registry['updated'] = datetime.now().isoformat()
    registry['total_tools'] = len(actual_tools)
    
    # 更新類別清單
    categories = list(set(tool['category'] for tool in actual_tools))
    registry['categories'] = sorted(categories)
    
    # 更新專案資訊
    registry['projects']['excel_report_converter'] = {
        'name': 'Excel報表轉換系統',
        'description': '監造與營造報表處理和分析系統',
        'status': 'active',
        'tools': [tool['id'] for tool in actual_tools if tool['category'] in ['excel_processing', 'data_analysis']],
        'databases': ['excel_reports.db'],
        'last_updated': datetime.now().isoformat()
    }
    
    registry['projects']['template_system'] = {
        'name': '範本轉換系統',
        'description': '基於範本的高效轉換系統',
        'status': 'active',
        'tools': [tool['id'] for tool in actual_tools if tool['category'] in ['template_analysis', 'strategy_analysis']],
        'last_updated': datetime.now().isoformat()
    }
    
    print(f"  ✅ 更新註冊表: {len(actual_tools)} 個工具, {len(categories)} 個類別")
    return registry

def save_updated_registry(registry):
    """儲存更新後的註冊表"""
    
    registry_path = 'MCP_Toolbox/data/project_tools_registry.json'
    
    # 確保目錄存在
    os.makedirs(os.path.dirname(registry_path), exist_ok=True)
    
    # 儲存註冊表
    with open(registry_path, 'w', encoding='utf-8') as f:
        json.dump(registry, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"  💾 註冊表已儲存: {registry_path}")
    
    # 建立備份
    backup_path = f"MCP_Toolbox/data/project_tools_registry_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(registry, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"  📦 備份已建立: {backup_path}")

def verify_fix_results():
    """驗證修復結果"""
    
    print("  🔍 驗證修復結果...")
    
    # 重新執行現實檢查
    from mcp_tools_reality_check import check_mcp_tools_reality
    
    try:
        reality_check, actual_tools = check_mcp_tools_reality()
        
        working_tools = [t for t in reality_check['available_tools'] if t.get('actually_exists', False)]
        total_tools = len(reality_check['available_tools'])
        
        print(f"  📊 驗證結果: {len(working_tools)}/{total_tools} 個工具可用")
        
        if len(working_tools) > 0:
            print("  ✅ MCP工具箱修復成功！")
            
            print("  📋 可用工具:")
            for tool in working_tools:
                print(f"    • {tool['name']}")
        else:
            print("  ⚠️ 仍有問題需要進一步修復")
            
    except Exception as e:
        print(f"  ❌ 驗證過程出錯: {e}")

def main():
    """主函數"""
    
    print("🚀 MCP工具箱修復器")
    print("=" * 40)
    print("🎯 目標: 修復工具註冊表，確保所有工具路徑正確")
    
    updated_registry = fix_mcp_toolbox()
    
    print("\n" + "=" * 50)
    print("🎉 MCP工具箱修復完成！")
    
    print(f"\n📋 修復摘要:")
    print(f"  • 總工具數: {updated_registry['total_tools']}")
    print(f"  • 類別數: {len(updated_registry['categories'])}")
    print(f"  • 專案數: {len(updated_registry['projects'])}")
    print(f"  • 更新時間: {updated_registry['updated']}")
    
    return updated_registry

if __name__ == '__main__':
    main()