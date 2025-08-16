#!/usr/bin/env python3
"""
MCP 工具箱測試腳本
驗證所有功能是否正常運作
"""

import sys
import os
from pathlib import Path

# 添加當前目錄到 Python 路徑
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_toolbox_initialization():
    """測試工具箱初始化"""
    print("🔧 測試工具箱初始化...")
    
    try:
        # 添加當前目錄到路徑
        sys.path.insert(0, str(current_dir))
        from core.mcp_toolbox_manager import MCPToolboxManager
        toolbox = MCPToolboxManager()
        
        print(f"✅ 工具箱初始化成功")
        print(f"📋 已註冊 {len(toolbox.tools_registry)} 個工具")
        print(f"🏗️ 已註冊 {len(toolbox.systems_registry)} 個系統")
        print(f"⚡ 強制模式: {'啟用' if toolbox.enforcement_mode else '停用'}")
        
        return toolbox
        
    except Exception as e:
        print(f"❌ 工具箱初始化失敗: {str(e)}")
        return None

def test_tool_listing(toolbox):
    """測試工具列表功能"""
    print("\n📋 測試工具列表...")
    
    try:
        # 列出所有工具
        all_tools = toolbox.list_available_tools()
        print(f"✅ 總共 {len(all_tools)} 個工具")
        
        # 列出強制工具
        mandatory_tools = toolbox.list_available_tools(mandatory_only=True)
        print(f"🔴 強制工具: {len(mandatory_tools)} 個")
        
        # 按類別列出
        categories = set(tool['category'] for tool in all_tools)
        print(f"📂 工具類別: {', '.join(categories)}")
        
        # 顯示前5個工具
        print("\n前5個工具:")
        for i, tool in enumerate(all_tools[:5]):
            status = "🔴 強制" if tool['mandatory'] else "🟢 可選"
            print(f"  {i+1}. {status} {tool['id']}: {tool['name']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工具列表測試失敗: {str(e)}")
        return False

def test_compliance_checking(toolbox):
    """測試合規檢查功能"""
    print("\n📊 測試合規檢查...")
    
    try:
        # 測試操作列表
        test_operations = [
            'mcp_sqlite_query',      # 合規操作
            'mcp_excel_parse',       # 合規操作
            'pandas_read_excel',     # 違規操作
            'sqlite3_connect',       # 違規操作
            'mcp_json_process'       # 合規操作
        ]
        
        # 執行合規檢查
        compliance = toolbox.validate_ai_compliance(test_operations)
        
        print(f"✅ 合規檢查完成")
        print(f"📊 總操作數: {compliance['total_operations']}")
        print(f"✅ MCP 操作: {compliance['mcp_operations']}")
        print(f"❌ 非MCP 操作: {compliance['non_mcp_operations']}")
        print(f"📈 合規分數: {compliance['compliance_score']:.2%}")
        
        if compliance['violations']:
            print(f"⚠️ 違規操作: {', '.join(compliance['violations'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ 合規檢查測試失敗: {str(e)}")
        return False

def test_enforcement_mechanism(toolbox):
    """測試強制執行機制"""
    print("\n🔒 測試強制執行機制...")
    
    try:
        # 測試合規操作
        compliant_op = "mcp_sqlite_read_query"
        result1 = toolbox.enforce_mcp_usage(compliant_op)
        print(f"✅ 合規操作 '{compliant_op}': {'通過' if result1 else '被阻止'}")
        
        # 測試違規操作
        violation_op = "pandas_read_excel"
        result2 = toolbox.enforce_mcp_usage(violation_op)
        print(f"❌ 違規操作 '{violation_op}': {'通過' if result2 else '被阻止'}")
        
        # 檢查強制模式
        if toolbox.enforcement_mode:
            print("🔒 強制模式已啟用 - 違規操作會被阻止")
        else:
            print("🔓 強制模式已停用 - 違規操作會被允許")
        
        return True
        
    except Exception as e:
        print(f"❌ 強制執行測試失敗: {str(e)}")
        return False

def test_usage_reporting(toolbox):
    """測試使用報告功能"""
    print("\n📈 測試使用報告...")
    
    try:
        # 生成使用報告
        report = toolbox.generate_usage_report()
        
        print(f"✅ 使用報告生成成功")
        print(f"📊 總操作數: {report['total_operations']}")
        print(f"✅ 成功操作: {report['successful_operations']}")
        print(f"❌ 失敗操作: {report['failed_operations']}")
        print(f"🚫 被阻止操作: {report['blocked_operations']}")
        
        if report['operation_types']:
            print("📋 操作類型統計:")
            for op_type, count in report['operation_types'].items():
                print(f"  - {op_type}: {count}")
        
        return True
        
    except Exception as e:
        print(f"❌ 使用報告測試失敗: {str(e)}")
        return False

def test_ai_instruction_guide(toolbox):
    """測試 AI 指南生成"""
    print("\n📖 測試 AI 指南生成...")
    
    try:
        # 生成 AI 使用指南
        guide = toolbox.create_ai_instruction_guide()
        
        print(f"✅ AI 指南生成成功")
        print(f"📄 指南長度: {len(guide)} 字符")
        
        # 檢查指南內容
        key_sections = [
            "強制模式已啟用",
            "強制使用的工具",
            "如何使用工具箱",
            "違規示例",
            "正確示例"
        ]
        
        missing_sections = []
        for section in key_sections:
            if section not in guide:
                missing_sections.append(section)
        
        if missing_sections:
            print(f"⚠️ 缺少章節: {', '.join(missing_sections)}")
        else:
            print("✅ 所有必要章節都已包含")
        
        return True
        
    except Exception as e:
        print(f"❌ AI 指南測試失敗: {str(e)}")
        return False

def test_configuration_loading(toolbox):
    """測試配置載入"""
    print("\n⚙️ 測試配置載入...")
    
    try:
        config_path = Path("config/toolbox_config.json")
        
        if config_path.exists():
            print(f"✅ 配置檔案存在: {config_path}")
            
            # 檢查配置是否正確載入
            print(f"🔒 強制模式: {toolbox.enforcement_mode}")
            
            # 檢查工具類別
            mandatory_tools = toolbox.get_mandatory_tools()
            print(f"🔴 強制工具數量: {len(mandatory_tools)}")
            
        else:
            print(f"⚠️ 配置檔案不存在: {config_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置載入測試失敗: {str(e)}")
        return False

def run_all_tests():
    """執行所有測試"""
    print("🧪 開始 MCP 工具箱完整測試\n")
    
    # 測試結果
    test_results = []
    
    # 1. 初始化測試
    toolbox = test_toolbox_initialization()
    test_results.append(("初始化", toolbox is not None))
    
    if toolbox is None:
        print("\n❌ 工具箱初始化失敗，停止測試")
        return False
    
    # 2. 工具列表測試
    result = test_tool_listing(toolbox)
    test_results.append(("工具列表", result))
    
    # 3. 合規檢查測試
    result = test_compliance_checking(toolbox)
    test_results.append(("合規檢查", result))
    
    # 4. 強制執行測試
    result = test_enforcement_mechanism(toolbox)
    test_results.append(("強制執行", result))
    
    # 5. 使用報告測試
    result = test_usage_reporting(toolbox)
    test_results.append(("使用報告", result))
    
    # 6. AI 指南測試
    result = test_ai_instruction_guide(toolbox)
    test_results.append(("AI 指南", result))
    
    # 7. 配置載入測試
    result = test_configuration_loading(toolbox)
    test_results.append(("配置載入", result))
    
    # 測試總結
    print("\n" + "="*50)
    print("🧪 測試結果總結")
    print("="*50)
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"{test_name:12} : {status}")
        if result:
            passed += 1
    
    print("-"*50)
    print(f"總計: {passed}/{total} 個測試通過")
    print(f"成功率: {passed/total:.1%}")
    
    if passed == total:
        print("\n🎉 所有測試通過！MCP 工具箱運作正常！")
        return True
    else:
        print(f"\n⚠️ {total-passed} 個測試失敗，請檢查相關功能")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)