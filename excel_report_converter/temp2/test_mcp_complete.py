"""
完整測試 MCP 系統功能
"""

import os
from excel_report_converter_mcp import ExcelReportMCP

def test_complete_mcp_system():
    """完整測試 MCP 系統"""
    print("=== 完整 MCP 系統測試 ===")
    
    # 初始化 MCP 系統
    mcp = ExcelReportMCP()
    print("✓ MCP 系統初始化成功")
    
    # 1. 測試範本註冊
    print("\n--- 測試範本註冊 ---")
    try:
        daily_template_path = os.path.abspath("templates/daily_template.xlsx")
        weekly_template_path = os.path.abspath("templates/weekly_template.xlsx")
        
        if os.path.exists(daily_template_path):
            daily_template_id = mcp.register_template(daily_template_path, "daily")
            print(f"✓ 日報表範本註冊成功，ID: {daily_template_id}")
        else:
            print("✗ 日報表範本檔案不存在")
        
        if os.path.exists(weekly_template_path):
            weekly_template_id = mcp.register_template(weekly_template_path, "weekly")
            print(f"✓ 週報表範本註冊成功，ID: {weekly_template_id}")
        else:
            print("✗ 週報表範本檔案不存在")
            
    except Exception as e:
        print(f"✗ 範本註冊失敗: {e}")
    
    # 2. 測試範本查詢
    print("\n--- 測試範本查詢 ---")
    templates = mcp.template_manager.get_all_templates()
    print(f"已註冊範本數量: {len(templates)}")
    for template in templates:
        print(f"  - {template.get('template_name')} ({template.get('report_type')})")
    
    # 3. 測試檔案處理
    print("\n--- 測試檔案處理 ---")
    try:
        test_file_path = os.path.abspath("data/test_daily_write.xlsx")
        if os.path.exists(test_file_path):
            result = mcp.process_excel_file(test_file_path)
            print(f"檔案處理結果: {result.get('success')}")
            print(f"處理訊息: {result.get('message')}")
            print(f"報表類型: {result.get('report_type')}")
            print(f"處理工作表數: {result.get('sheets_processed')}")
            
            for sheet_result in result.get('results', []):
                print(f"  - 工作表: {sheet_result.get('sheet_name')}")
                print(f"    格式匹配: {sheet_result.get('format_matched')}")
                print(f"    使用範本: {sheet_result.get('template_used')}")
        else:
            print("✗ 測試檔案不存在")
            
    except Exception as e:
        print(f"✗ 檔案處理失敗: {e}")
    
    # 4. 測試資料查詢
    print("\n--- 測試資料查詢 ---")
    try:
        all_reports = mcp.query_reports()
        print(f"總報表數量: {len(all_reports)}")
        
        daily_reports = mcp.query_reports(report_type="daily")
        print(f"日報表數量: {len(daily_reports)}")
        
        for report in daily_reports[:3]:  # 只顯示前3筆
            print(f"  - ID: {report.get('id')}, 檔案: {report.get('source_file_name')}")
            print(f"    類型: {report.get('report_type')}, 匹配: {report.get('format_matched')}")
            
    except Exception as e:
        print(f"✗ 資料查詢失敗: {e}")
    
    # 5. 測試統計資訊
    print("\n--- 測試統計資訊 ---")
    try:
        stats = mcp.get_database_stats()
        print("資料庫統計:")
        print(f"  總報表數: {stats.get('total_reports')}")
        print(f"  總範本數: {stats.get('total_templates')}")
        print(f"  格式匹配率: {stats.get('format_match_rate', 0):.2%}")
        print(f"  按類型統計: {stats.get('by_type')}")
        
    except Exception as e:
        print(f"✗ 統計資訊獲取失敗: {e}")
    
    print("\n=== 測試完成 ===")

if __name__ == "__main__":
    test_complete_mcp_system()