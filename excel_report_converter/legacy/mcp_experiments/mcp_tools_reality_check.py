#!/usr/bin/env python3
"""
MCP工具實際可用性檢查
檢查真正可用的MCP工具和Excel操作能力
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

def check_mcp_tools_reality():
    """檢查MCP工具的實際可用性"""
    
    print("🔍 MCP工具實際可用性檢查")
    print("=" * 50)
    
    reality_check = {
        'timestamp': datetime.now().isoformat(),
        'mcp_services': {},
        'excel_capabilities': {},
        'available_tools': [],
        'limitations': [],
        'recommendations': []
    }
    
    # 1. 檢查Context7服務
    print("📊 Step 1: 檢查Context7 MCP服務")
    context7_status = check_context7_service()
    reality_check['mcp_services']['context7'] = context7_status
    
    # 2. 檢查Excel操作能力
    print("📄 Step 2: 檢查Excel操作能力")
    excel_status = check_excel_capabilities()
    reality_check['excel_capabilities'] = excel_status
    
    # 3. 檢查MCP工具箱
    print("🧰 Step 3: 檢查MCP工具箱")
    toolbox_status = check_mcp_toolbox()
    reality_check['available_tools'] = toolbox_status
    
    # 4. 識別限制和建議
    print("⚠️ Step 4: 識別限制和建議")
    limitations, recommendations = analyze_limitations_and_recommendations(
        context7_status, excel_status, toolbox_status
    )
    reality_check['limitations'] = limitations
    reality_check['recommendations'] = recommendations
    
    # 5. 生成實際可用工具清單
    print("✅ Step 5: 生成實際可用工具清單")
    actual_tools = generate_actual_tools_list(reality_check)
    
    return reality_check, actual_tools

def check_context7_service():
    """檢查Context7服務狀態"""
    
    context7_path = 'src/mcp_integration/context7_service.py'
    
    status = {
        'exists': os.path.exists(context7_path),
        'functional': False,
        'capabilities': [],
        'limitations': []
    }
    
    if status['exists']:
        print(f"  ✅ Context7服務檔案存在: {context7_path}")
        
        # 檢查實際功能
        try:
            # 這裡應該測試實際的MCP連接
            # 但基於現有代碼，主要是包裝器
            status['capabilities'] = [
                '代碼分析包裝器',
                '文檔生成接口',
                '緩存機制'
            ]
            status['limitations'] = [
                '需要實際MCP服務運行',
                '可能需要網絡連接',
                '依賴外部服務'
            ]
            print(f"  📋 功能: {', '.join(status['capabilities'])}")
            print(f"  ⚠️ 限制: {', '.join(status['limitations'])}")
            
        except Exception as e:
            print(f"  ❌ Context7服務測試失敗: {e}")
            status['limitations'].append(f"測試失敗: {e}")
    else:
        print(f"  ❌ Context7服務檔案不存在")
    
    return status

def check_excel_capabilities():
    """檢查Excel操作能力"""
    
    excel_tools = {
        'pandas': {'available': False, 'capabilities': []},
        'openpyxl': {'available': False, 'capabilities': []},
        'xlsxwriter': {'available': False, 'capabilities': []},
        'existing_parsers': {'available': False, 'capabilities': []}
    }
    
    # 檢查pandas
    try:
        import pandas as pd
        excel_tools['pandas']['available'] = True
        excel_tools['pandas']['capabilities'] = [
            'Excel檔案讀取',
            '資料分析',
            '基本寫入'
        ]
        print("  ✅ Pandas可用 - Excel讀取和分析")
    except ImportError:
        print("  ❌ Pandas不可用")
    
    # 檢查openpyxl
    try:
        import openpyxl
        excel_tools['openpyxl']['available'] = True
        excel_tools['openpyxl']['capabilities'] = [
            'Excel檔案讀寫',
            '格式化',
            '樣式設定',
            '公式支援'
        ]
        print("  ✅ OpenPyXL可用 - 完整Excel操作")
    except ImportError:
        print("  ❌ OpenPyXL不可用")
    
    # 檢查現有解析器
    parser_path = 'src/input_layer/enhanced_excel_parser.py'
    if os.path.exists(parser_path):
        excel_tools['existing_parsers']['available'] = True
        excel_tools['existing_parsers']['capabilities'] = [
            '增強型Excel解析',
            '多工作表處理',
            '結構分析'
        ]
        print(f"  ✅ 現有解析器可用: {parser_path}")
    else:
        print("  ❌ 現有解析器不存在")
    
    return excel_tools

def check_mcp_toolbox():
    """檢查MCP工具箱實際工具"""
    
    available_tools = []
    
    # 檢查工具註冊表
    registry_path = 'MCP_Toolbox/data/project_tools_registry.json'
    if os.path.exists(registry_path):
        try:
            with open(registry_path, 'r', encoding='utf-8') as f:
                registry = json.load(f)
            
            print(f"  📋 工具註冊表: {len(registry.get('tools', []))} 個工具")
            
            for tool in registry.get('tools', []):
                tool_info = {
                    'id': tool.get('id', 'unknown'),
                    'name': tool.get('name', 'Unknown'),
                    'path': tool.get('path', ''),
                    'category': tool.get('category', 'unknown'),
                    'status': tool.get('status', 'unknown'),
                    'actually_exists': False
                }
                
                # 檢查檔案是否實際存在
                if tool_info['path']:
                    # 直接使用路徑，不加前綴
                    check_path = tool_info['path']
                    if check_path.startswith('../'):
                        check_path = check_path[3:]  # 移除 '../'
                    
                    if os.path.exists(check_path):
                        tool_info['actually_exists'] = True
                        print(f"    ✅ {tool_info['name']} - 檔案存在: {check_path}")
                    else:
                        print(f"    ❌ {tool_info['name']} - 檔案不存在: {check_path}")
                
                available_tools.append(tool_info)
                
        except Exception as e:
            print(f"  ❌ 讀取工具註冊表失敗: {e}")
    else:
        print("  ❌ 工具註冊表不存在")
    
    return available_tools

def analyze_limitations_and_recommendations(context7_status, excel_status, toolbox_status):
    """分析限制和建議"""
    
    limitations = []
    recommendations = []
    
    # Context7限制
    if not context7_status.get('functional', False):
        limitations.append("Context7 MCP服務可能無法正常運行")
        recommendations.append("考慮使用本地代碼分析工具替代MCP服務")
    
    # Excel操作限制
    excel_available = any(tool['available'] for tool in excel_status.values())
    if not excel_available:
        limitations.append("缺少Excel操作庫")
        recommendations.append("安裝pandas和openpyxl: pip install pandas openpyxl")
    
    # 工具箱限制
    working_tools = [t for t in toolbox_status if t.get('actually_exists', False)]
    if len(working_tools) < len(toolbox_status):
        limitations.append(f"註冊的{len(toolbox_status)}個工具中只有{len(working_tools)}個實際可用")
        recommendations.append("清理工具註冊表，移除不存在的工具")
    
    # 整體建議
    recommendations.extend([
        "優先使用現有的Python庫(pandas, openpyxl)進行Excel操作",
        "將MCP服務作為增強功能，而非核心依賴",
        "建立本地工具優先，MCP輔助的架構"
    ])
    
    return limitations, recommendations

def generate_actual_tools_list(reality_check):
    """生成實際可用工具清單"""
    
    actual_tools = {
        'excel_operations': [],
        'data_processing': [],
        'mcp_services': [],
        'analysis_tools': []
    }
    
    # Excel操作工具
    excel_caps = reality_check['excel_capabilities']
    if excel_caps.get('pandas', {}).get('available'):
        actual_tools['excel_operations'].append('Pandas - Excel讀取和資料分析')
    if excel_caps.get('openpyxl', {}).get('available'):
        actual_tools['excel_operations'].append('OpenPyXL - 完整Excel讀寫和格式化')
    
    # 現有工具
    for tool in reality_check['available_tools']:
        if tool.get('actually_exists'):
            category = tool.get('category', 'other')
            tool_desc = f"{tool['name']} - {tool['path']}"
            
            if category == 'excel_processing':
                actual_tools['excel_operations'].append(tool_desc)
            elif category == 'data_analysis':
                actual_tools['analysis_tools'].append(tool_desc)
            elif category == 'mcp_integration':
                actual_tools['mcp_services'].append(tool_desc)
            else:
                actual_tools['data_processing'].append(tool_desc)
    
    return actual_tools

def main():
    """主函數"""
    
    print("🚀 MCP工具實際可用性檢查器")
    print("=" * 40)
    print("🎯 目標: 確認真正可用的MCP工具和Excel操作能力")
    
    reality_check, actual_tools = check_mcp_tools_reality()
    
    # 儲存結果
    output_path = 'output/mcp_tools_reality_check.json'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'reality_check': reality_check,
            'actual_tools': actual_tools
        }, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n💾 檢查結果已儲存: {output_path}")
    
    # 顯示摘要
    print("\n" + "=" * 50)
    print("📋 實際可用工具摘要:")
    
    for category, tools in actual_tools.items():
        if tools:
            print(f"\n🔧 {category.replace('_', ' ').title()}:")
            for tool in tools:
                print(f"  • {tool}")
        else:
            print(f"\n❌ {category.replace('_', ' ').title()}: 無可用工具")
    
    print(f"\n⚠️ 主要限制:")
    for limitation in reality_check['limitations']:
        print(f"  • {limitation}")
    
    print(f"\n💡 建議:")
    for recommendation in reality_check['recommendations']:
        print(f"  • {recommendation}")
    
    return reality_check, actual_tools

if __name__ == '__main__':
    main()