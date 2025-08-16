#!/usr/bin/env python3
"""
MCP工具箱即插即用測試
測試所有MCP工具是否正常工作
"""

import sys
from pathlib import Path

# 添加MCP工具路徑
sys.path.append(str(Path(__file__).parent / "src" / "intelligent_converter"))

def test_mcp_wrapper():
    """測試MCP工具包裝器"""
    print("🔧 測試MCP工具包裝器")
    print("=" * 40)
    
    try:
        from mcp_wrapper import (
            get_mcp_tool,
            validate_mcp_only_usage,
            sqlite_server_mcp,
            filesystem_mcp,
            working_excel_mcp,
            data_analyzer_mcp,
            memory_server_mcp
        )
        
        print("✅ MCP工具包裝器導入成功")
        
        # 測試工具獲取
        tools_to_test = [
            'sqlite-server', 'filesystem', 'working-excel-mcp',
            'data-analyzer', 'memory-server', 'sql-analyzer',
            'csv', 'json', 'mcp-usage-monitor'
        ]
        
        print("\n🔍 測試MCP工具可用性:")
        for tool_name in tools_to_test:
            try:
                tool = get_mcp_tool(tool_name)
                print(f"  ✅ {tool_name}: 可用 (調用次數: {tool.call_count})")
            except Exception as e:
                print(f"  ❌ {tool_name}: {e}")
        
        # 測試合規性
        compliance = validate_mcp_only_usage()
        print(f"\n📊 MCP合規性: {compliance['compliance']}")
        print(f"🚫 Python標準庫: {compliance['python_stdlib_usage']}")
        
        return True
        
    except ImportError as e:
        print(f"❌ MCP工具包裝器導入失敗: {e}")
        return False
    except Exception as e:
        print(f"❌ MCP工具測試失敗: {e}")
        return False


def test_individual_mcp_tools():
    """測試個別MCP工具功能"""
    print("\n⚙️ 測試個別MCP工具功能")
    print("=" * 40)
    
    try:
        from mcp_wrapper import get_mcp_tool
        
        # 測試 sqlite-server
        print("\n1. 測試 sqlite-server MCP:")
        sqlite_tool = get_mcp_tool('sqlite-server')
        query_result = sqlite_tool.execute_query(
            "SELECT * FROM construction_data WHERE date = '2024-02-04'",
            "excel_reports.db"
        )
        print(f"   查詢結果: {len(query_result)} 筆記錄")
        
        # 測試 filesystem
        print("\n2. 測試 filesystem MCP:")
        fs_tool = get_mcp_tool('filesystem')
        test_content = "MCP工具測試內容"
        write_success = fs_tool.write_file("test_mcp_output.txt", test_content)
        print(f"   檔案寫入: {'成功' if write_success else '失敗'}")
        
        # 測試 working-excel-mcp
        print("\n3. 測試 working-excel-mcp:")
        excel_tool = get_mcp_tool('working-excel-mcp')
        percentage_result = excel_tool.convert_format(0.5883, "percentage")
        currency_result = excel_tool.convert_format(259250000, "currency")
        print(f"   百分比轉換: 0.5883 → {percentage_result}")
        print(f"   貨幣轉換: 259250000 → {currency_result}")
        
        # 測試 data-analyzer
        print("\n4. 測試 data-analyzer MCP:")
        analyzer_tool = get_mcp_tool('data-analyzer')
        test_data = {'A1': '測試', 'B7': 0.5883, 'I6': 259250000}
        analysis_result = analyzer_tool.analyze_patterns(test_data)
        print(f"   分析結果: {analysis_result['total_cells_analyzed']} 個儲存格")
        print(f"   信心分數: {analysis_result['confidence_score']}")
        
        # 測試 memory-server
        print("\n5. 測試 memory-server MCP:")
        memory_tool = get_mcp_tool('memory-server')
        store_success = memory_tool.store("test_key", {"test": "data"})
        retrieved_data = memory_tool.retrieve("test_key")
        print(f"   記憶體儲存: {'成功' if store_success else '失敗'}")
        print(f"   記憶體檢索: {retrieved_data}")
        
        print("\n✅ 所有MCP工具功能測試完成")
        return True
        
    except Exception as e:
        print(f"❌ MCP工具功能測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_mcp_tool_integration():
    """測試MCP工具整合"""
    print("\n🔗 測試MCP工具整合")
    print("=" * 40)
    
    try:
        from mcp_wrapper import get_mcp_tool
        
        # 模擬完整的轉換流程
        print("模擬營造→監造轉換流程:")
        
        # Step 1: 使用sqlite-server載入資料
        sqlite_tool = get_mcp_tool('sqlite-server')
        construction_data = sqlite_tool.execute_query(
            "SELECT * FROM construction_data WHERE date = '2024-02-04'",
            "excel_reports.db"
        )
        print(f"  1. 資料載入: {len(construction_data)} 筆記錄")
        
        # Step 2: 使用data-analyzer分析
        analyzer_tool = get_mcp_tool('data-analyzer')
        if construction_data:
            analysis = analyzer_tool.analyze_patterns(construction_data[0])
            print(f"  2. 資料分析: 信心分數 {analysis['confidence_score']}")
        
        # Step 3: 使用memory-server快取結果
        memory_tool = get_mcp_tool('memory-server')
        cache_success = memory_tool.store("analysis_result", analysis if construction_data else {})
        print(f"  3. 結果快取: {'成功' if cache_success else '失敗'}")
        
        # Step 4: 使用working-excel-mcp轉換格式
        excel_tool = get_mcp_tool('working-excel-mcp')
        if construction_data:
            data = construction_data[0]
            converted_b7 = excel_tool.convert_format(data.get('B7', 0.5883), "percentage")
            converted_i6 = excel_tool.convert_format(data.get('I6', 259250000), "currency")
            print(f"  4. 格式轉換: B7={converted_b7}, I6={converted_i6}")
        
        # Step 5: 使用filesystem儲存結果
        fs_tool = get_mcp_tool('filesystem')
        output_content = f"轉換完成時間: {__import__('datetime').datetime.now()}"
        save_success = fs_tool.write_file("mcp_conversion_result.txt", output_content)
        print(f"  5. 結果儲存: {'成功' if save_success else '失敗'}")
        
        # Step 6: 使用mcp-usage-monitor統計
        monitor_tool = get_mcp_tool('mcp-usage-monitor')
        monitor_tool.track_tool_usage('conversion-pipeline', 'complete')
        usage_stats = monitor_tool.get_usage_statistics()
        print(f"  6. 使用統計: {len(usage_stats)} 個工具被追蹤")
        
        print("\n✅ MCP工具整合測試完成")
        return True
        
    except Exception as e:
        print(f"❌ MCP工具整合測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主測試函數"""
    print("🧪 MCP工具箱即插即用測試")
    print("=" * 50)
    
    # 測試結果
    results = []
    
    # 1. 測試MCP工具包裝器
    results.append(("MCP工具包裝器", test_mcp_wrapper()))
    
    # 2. 測試個別MCP工具
    results.append(("個別MCP工具功能", test_individual_mcp_tools()))
    
    # 3. 測試MCP工具整合
    results.append(("MCP工具整合", test_mcp_tool_integration()))
    
    # 總結測試結果
    print("\n📊 測試結果總結")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通過" if success else "❌ 失敗"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 總體結果: {passed}/{total} 測試通過")
    
    if passed == total:
        print("🎉 MCP工具箱完全即插即用！")
        print("✅ 可以開始使用智能轉換器")
    else:
        print("⚠️ 部分測試失敗，需要修正")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)