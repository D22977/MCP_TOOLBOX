#!/usr/bin/env python3
"""
測試真實檔案處理
使用實際的營造報表檔案測試系統功能
"""

import os
import sys
import json
from datetime import datetime

# 添加 src 目錄到路徑
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_real_file_processing():
    """測試真實檔案處理"""
    print("🚀 開始測試真實檔案處理\n")
    
    # 尋找測試檔案
    test_files = find_test_files()
    
    if not test_files:
        print("❌ 找不到測試檔案")
        return
    
    print(f"📁 找到 {len(test_files)} 個測試檔案")
    
    # 測試每個檔案
    for i, file_path in enumerate(test_files[:3], 1):  # 只測試前3個
        print(f"\n📊 測試檔案 {i}: {os.path.basename(file_path)}")
        test_single_file(file_path)

def find_test_files():
    """尋找測試檔案"""
    test_files = []
    base_dir = os.path.dirname(__file__)
    
    # 搜尋路徑
    search_paths = [
        "file_convert/營造日周月報表/日報表/113.02",
        "file_convert/營造日周月報表/週報/113.02", 
        "file_convert/營造日周月報表/月報/113.02",
        "data"
    ]
    
    for search_path in search_paths:
        full_path = os.path.join(base_dir, search_path)
        if os.path.exists(full_path):
            for file in os.listdir(full_path):
                if file.endswith('.xlsx') and not file.startswith('~'):
                    test_files.append(os.path.join(full_path, file))
    
    return test_files

def test_single_file(file_path):
    """測試單個檔案"""
    try:
        # 檢查檔案是否存在
        if not os.path.exists(file_path):
            print(f"   ❌ 檔案不存在: {file_path}")
            return
        
        # 獲取檔案資訊
        file_size = os.path.getsize(file_path)
        print(f"   📏 檔案大小: {file_size:,} bytes")
        
        # 判斷報表類型
        report_type = identify_report_type(file_path)
        print(f"   📋 報表類型: {report_type}")
        
        # 嘗試載入 Excel 檔案
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(file_path, read_only=True)
            sheet_names = workbook.sheetnames
            print(f"   📄 工作表數量: {len(sheet_names)}")
            print(f"   📝 工作表名稱: {', '.join(sheet_names[:3])}{'...' if len(sheet_names) > 3 else ''}")
            
            # 檢查第一個工作表的內容
            first_sheet = workbook[sheet_names[0]]
            max_row = min(first_sheet.max_row, 10)
            max_col = min(first_sheet.max_column, 10)
            print(f"   📊 資料範圍: {max_row} 行 x {max_col} 欄")
            
            # 顯示前幾個非空儲存格
            sample_data = []
            for row in range(1, min(6, max_row + 1)):
                for col in range(1, min(6, max_col + 1)):
                    cell = first_sheet.cell(row=row, column=col)
                    if cell.value:
                        sample_data.append(f"({row},{col}): {str(cell.value)[:20]}")
                        if len(sample_data) >= 5:
                            break
                if len(sample_data) >= 5:
                    break
            
            if sample_data:
                print(f"   📝 樣本資料:")
                for data in sample_data:
                    print(f"      {data}")
            
            workbook.close()
            print(f"   ✅ 檔案讀取成功")
            
        except Exception as e:
            print(f"   ❌ 檔案讀取失敗: {str(e)}")
        
        # 測試格式分析
        test_format_analysis(file_path, report_type)
        
    except Exception as e:
        print(f"   ❌ 測試失敗: {str(e)}")

def identify_report_type(file_path):
    """識別報表類型"""
    filename = os.path.basename(file_path).lower()
    
    if '_write' in filename or '日報' in filename:
        return 'daily'
    elif '週報' in filename or 'week' in filename:
        return 'weekly'
    elif '月報' in filename or 'month' in filename:
        return 'monthly'
    else:
        return 'unknown'

def test_format_analysis(file_path, report_type):
    """測試格式分析"""
    try:
        print(f"   🔍 開始格式分析...")
        
        # 模擬格式分析結果
        analysis_result = {
            'file_path': file_path,
            'report_type': report_type,
            'analysis_time': datetime.now().isoformat(),
            'structure': {
                'sheets_count': 0,
                'has_header': False,
                'has_data_table': False,
                'estimated_records': 0
            }
        }
        
        # 實際分析檔案結構
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(file_path, read_only=True)
            
            analysis_result['structure']['sheets_count'] = len(workbook.sheetnames)
            
            # 分析第一個工作表
            first_sheet = workbook[workbook.sheetnames[0]]
            
            # 檢查是否有標題
            header_keywords = ['日期', '項目', '進度', '金額', '工程', '填報']
            header_found = False
            
            for row in range(1, min(6, first_sheet.max_row + 1)):
                for col in range(1, min(10, first_sheet.max_column + 1)):
                    cell_value = first_sheet.cell(row=row, column=col).value
                    if cell_value and any(keyword in str(cell_value) for keyword in header_keywords):
                        header_found = True
                        break
                if header_found:
                    break
            
            analysis_result['structure']['has_header'] = header_found
            analysis_result['structure']['has_data_table'] = first_sheet.max_row > 5
            analysis_result['structure']['estimated_records'] = max(0, first_sheet.max_row - 3)
            
            workbook.close()
            
        except Exception as e:
            print(f"      ⚠️ 詳細分析失敗: {str(e)}")
        
        # 顯示分析結果
        print(f"   📊 格式分析結果:")
        print(f"      工作表數量: {analysis_result['structure']['sheets_count']}")
        print(f"      包含標題: {'是' if analysis_result['structure']['has_header'] else '否'}")
        print(f"      包含資料表: {'是' if analysis_result['structure']['has_data_table'] else '否'}")
        print(f"      預估記錄數: {analysis_result['structure']['estimated_records']}")
        
        # 儲存分析結果
        output_file = os.path.join(os.path.dirname(__file__), f"analysis_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        
        print(f"   💾 分析結果已儲存: {os.path.basename(output_file)}")
        
    except Exception as e:
        print(f"   ❌ 格式分析失敗: {str(e)}")

def test_mcp_tools_availability():
    """測試 MCP 工具可用性"""
    print("\n🔧 測試 MCP 工具可用性")
    
    # 檢查主要模組
    modules_to_test = [
        ('src.template_engine.adaptive_table_inserter', 'AdaptiveTableInserter'),
        ('src.business_logic.output_processor', 'OutputProcessor'),
        ('src.database.database_manager', 'DatabaseManager'),
        ('src.input_layer.enhanced_excel_parser', 'EnhancedExcelParser')
    ]
    
    for module_name, class_name in modules_to_test:
        try:
            module = __import__(module_name, fromlist=[class_name])
            cls = getattr(module, class_name)
            print(f"   ✅ {class_name} 可用")
        except ImportError as e:
            print(f"   ❌ {class_name} 導入失敗: {str(e)}")
        except AttributeError as e:
            print(f"   ❌ {class_name} 類別不存在: {str(e)}")
        except Exception as e:
            print(f"   ⚠️ {class_name} 測試異常: {str(e)}")

def main():
    """主函數"""
    print("=" * 60)
    print("🧪 Excel 報表轉換器 - 真實檔案測試")
    print("=" * 60)
    
    # 檢查專案結構
    print("📁 檢查專案結構...")
    base_dir = os.path.dirname(__file__)
    
    required_dirs = ['src', 'mcp_tools', 'templates', 'file_convert']
    missing_dirs = []
    
    for dir_name in required_dirs:
        dir_path = os.path.join(base_dir, dir_name)
        if os.path.exists(dir_path):
            print(f"   ✅ {dir_name}/ 存在")
        else:
            missing_dirs.append(dir_name)
            print(f"   ❌ {dir_name}/ 不存在")
    
    if missing_dirs:
        print(f"\n⚠️ 缺少目錄: {', '.join(missing_dirs)}")
        print("請確認專案結構完整")
        return
    
    # 測試 MCP 工具
    test_mcp_tools_availability()
    
    # 測試真實檔案
    test_real_file_processing()
    
    print("\n" + "=" * 60)
    print("🎯 測試完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()