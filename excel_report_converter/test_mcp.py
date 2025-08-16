import sys
sys.path.append('src/intelligent_converter')

try:
    from mcp_wrapper import sqlite_server_mcp
    print('✅ MCP工具載入成功')
    
    # 測試資料庫連接
    result = sqlite_server_mcp.execute_query('SELECT COUNT(*) as count FROM sqlite_master', 'excel_reports.db')
    print(f'✅ 資料庫連接成功，共有 {result[0]["count"]} 個物件')
    
    # 檢查是否有範本相關表格
    tables_result = sqlite_server_mcp.execute_query('SELECT name FROM sqlite_master WHERE type="table"', 'excel_reports.db')
    template_tables = [t['name'] for t in tables_result if any(keyword in t['name'] for keyword in ['template', 'conversion', 'variable'])]
    
    print(f'📊 範本相關表格: {len(template_tables)} 個')
    for table in template_tables:
        print(f'  - {table}')
        
except Exception as e:
    print(f'❌ 錯誤: {e}')
    import traceback
    traceback.print_exc()