#!/usr/bin/env python3
"""
直接製作範本 - 不寫新程式，使用現有工具
"""

from src.template_converter.excel_template_cleaner import ExcelTemplateCleaner
import os

def make_template_now():
    """直接製作範本"""
    
    print("🔧 使用現有工具製作範本...")
    
    # 原始檔案路徑
    source_file = "excel_report_converter/file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    # 輸出範本路徑
    output_file = "excel_report_converter/output/監造日報表_範本.xlsx"
    
    print(f"📄 來源: {os.path.basename(source_file)}")
    print(f"📋 輸出: {os.path.basename(output_file)}")
    
    # 創建清理器
    cleaner = ExcelTemplateCleaner()
    
    # 製作範本
    result = cleaner.clean_excel_to_template(source_file, output_file, "smart")
    
    if "error" in result:
        print(f"❌ 失敗: {result['error']}")
        return False
    else:
        print(f"✅ 成功製作範本!")
        print(f"📊 處理了 {result['sheets_processed']} 個工作表")
        print(f"📋 總儲存格: {result['cells_total']}")
        print(f"✅ 保留: {result['cells_kept']}")
        print(f"🧹 清空: {result['cells_cleared']}")
        return True

if __name__ == '__main__':
    make_template_now()