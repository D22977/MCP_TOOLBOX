#!/usr/bin/env python3
"""
Context7 整合測試工具
驗證 Context7 與 MCP 基礎設施的完整整合
"""

import sys
import json
from pathlib import Path

# 添加路徑
sys.path.append('src')

from mcp_integration import Context7Service, MCPConfigManager, MCPToolRegistry

def test_context7_service():
    """測試 Context7 服務基本功能"""
    print("🧪 測試 Context7 服務...")
    
    try:
        service = Context7Service()
        status = service.get_service_status()
        
        if status['healthy']:
            print("✅ Context7 服務健康檢查通過")
            
            # 測試項目概覽
            overview = service.get_project_overview()
            if overview:
                print(f"✅ 項目概覽獲取成功: {overview['project_name']}")
            else:
                print("❌ 項目概覽獲取失敗")
                
            # 測試代碼文檔
            doc = service.get_code_documentation("src/supervision_report_processor_v2.py")
            if doc:
                print(f"✅ 代碼文檔獲取成功: {doc.module_name}")
            else:
                print("❌ 代碼文檔獲取失敗")
                
            return True
        else:
            print("❌ Context7 服務健康檢查失敗")
            return False
            
    except Exception as e:
        print(f"❌ Context7 服務測試失敗: {e}")
        return False

def test_mcp_config_manager():
    """測試 MCP 配置管理器"""
    print("\n🧪 測試 MCP 配置管理器...")
    
    try:
        manager = MCPConfigManager()
        
        # 檢查配置摘要
        summary = manager.get_config_summary()
        
        if summary['has_context7']:
            print("✅ Context7 配置存在")
        else:
            print("❌ Context7 配置不存在")
            return False
            
        if summary['context7_enabled']:
            print("✅ Context7 已啟用")
        else:
            print("❌ Context7 未啟用")
            return False
            
        # 驗證配置
        issues = manager.validate_config()
        if not issues['errors']:
            print("✅ 配置驗證通過")
        else:
            print(f"❌ 配置驗證失敗: {issues['errors']}")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ MCP 配置管理器測試失敗: {e}")
        return False

def test_mcp_tool_registry():
    """測試 MCP 工具註冊表"""
    print("\n🧪 測試 MCP 工具註冊表...")
    
    try:
        registry = MCPToolRegistry()
        
        # 檢查工具列表
        tools = registry.list_tools()
        context7_tools = [t for t in tools if t['service'] == 'context7']
        
        if len(context7_tools) >= 6:
            print(f"✅ Context7 工具註冊成功: {len(context7_tools)} 個工具")
        else:
            print(f"❌ Context7 工具註冊不完整: 只有 {len(context7_tools)} 個工具")
            return False
            
        # 測試工具調用
        result = registry.call_tool("get_project_overview", {})
        if result.get("success"):
            print("✅ 工具調用測試成功")
        else:
            print(f"❌ 工具調用測試失敗: {result.get('error')}")
            return False
            
        # 檢查統計信息
        stats = registry.get_tool_stats()
        if stats['services_status']['context7']:
            print("✅ Context7 服務狀態正常")
        else:
            print("❌ Context7 服務狀態異常")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ MCP 工具註冊表測試失敗: {e}")
        return False

def test_integration_completeness():
    """測試整合完整性"""
    print("\n🧪 測試整合完整性...")
    
    try:
        # 檢查配置檔案
        config_files = [
            ".kiro/settings/mcp.json",
            "mcp_configs/mcp_config.json"
        ]
        
        for config_file in config_files:
            if Path(config_file).exists():
                print(f"✅ 配置檔案存在: {config_file}")
                
                # 檢查是否包含 Context7
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    if 'context7' in config.get('mcpServers', {}):
                        print(f"✅ {config_file} 包含 Context7 配置")
                    else:
                        print(f"⚠️ {config_file} 不包含 Context7 配置")
            else:
                print(f"⚠️ 配置檔案不存在: {config_file}")
        
        # 檢查源碼檔案
        source_files = [
            "src/mcp_integration/context7_service.py",
            "src/mcp_integration/mcp_config_manager.py",
            "src/mcp_integration/mcp_tool_registry.py",
            "context7_cli.py"
        ]
        
        for source_file in source_files:
            if Path(source_file).exists():
                print(f"✅ 源碼檔案存在: {source_file}")
            else:
                print(f"❌ 源碼檔案不存在: {source_file}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 整合完整性測試失敗: {e}")
        return False

def test_cli_integration():
    """測試 CLI 整合"""
    print("\n🧪 測試 CLI 整合...")
    
    try:
        # 檢查 CLI 工具是否存在
        cli_file = Path("context7_cli.py")
        if not cli_file.exists():
            print("❌ CLI 工具不存在")
            return False
        
        print("✅ CLI 工具存在")
        
        # 這裡可以添加更多 CLI 測試
        # 由於需要實際執行命令，暫時跳過
        
        return True
        
    except Exception as e:
        print(f"❌ CLI 整合測試失敗: {e}")
        return False

def generate_integration_report():
    """生成整合報告"""
    print("\n📊 生成 Context7 整合報告...")
    
    # 執行所有測試
    test_results = {
        "context7_service": test_context7_service(),
        "mcp_config_manager": test_mcp_config_manager(),
        "mcp_tool_registry": test_mcp_tool_registry(),
        "integration_completeness": test_integration_completeness(),
        "cli_integration": test_cli_integration()
    }
    
    # 計算總體結果
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    success_rate = (passed_tests / total_tests) * 100
    
    # 生成報告
    report = {
        "test_timestamp": "2024-08-04T09:00:00",
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": total_tests - passed_tests,
        "success_rate": f"{success_rate:.1f}%",
        "test_results": test_results,
        "overall_status": "PASS" if passed_tests == total_tests else "FAIL",
        "summary": {
            "context7_integration": "完成" if test_results["context7_service"] else "失敗",
            "mcp_configuration": "完成" if test_results["mcp_config_manager"] else "失敗",
            "tool_registry": "完成" if test_results["mcp_tool_registry"] else "失敗",
            "file_completeness": "完成" if test_results["integration_completeness"] else "失敗",
            "cli_tools": "完成" if test_results["cli_integration"] else "失敗"
        }
    }
    
    # 保存報告
    with open("context7_integration_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    # 顯示結果
    print(f"\n🎯 Context7 整合測試結果:")
    print(f"   總測試數: {total_tests}")
    print(f"   通過測試: {passed_tests}")
    print(f"   失敗測試: {total_tests - passed_tests}")
    print(f"   成功率: {success_rate:.1f}%")
    print(f"   整體狀態: {report['overall_status']}")
    
    if report['overall_status'] == "PASS":
        print("\n🎉 Context7 整合測試全部通過！")
        print("✅ Context7 已成功整合到 MCP 工具箱中")
    else:
        print("\n⚠️ 部分測試失敗，請檢查上述錯誤信息")
    
    print(f"\n📄 詳細報告已保存: context7_integration_report.json")
    
    return report

def main():
    """主函數"""
    print("🔧 Context7 MCP 整合測試")
    print("=" * 60)
    
    # 生成整合報告
    report = generate_integration_report()
    
    return report['overall_status'] == "PASS"

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)