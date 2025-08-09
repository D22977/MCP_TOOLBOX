#!/usr/bin/env python3
"""
從資料庫生成監造報表範本
"""
import sqlite3
import openpyxl
from openpyxl.workbook import Workbook
from openpyxl.styles import Font, Fill, Border, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import json
import ast

def generate_supervision_template_from_database():
    """從資料庫生成監造報表範本"""
    print('🏗️ 從資料庫生成監造報表範本')
    
    # 連接資料庫
    conn = sqlite3.connect('excel_reports.db')
    cursor = conn.cursor()
    
    # 使用正確的(i)版本檔案
    source_file = '2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx'
    output_file = 'templates/supervision_template_from_db.xlsx'
    
    print(f'📄 來源檔案: {source_file}')
    print(f'📄 輸出檔案: {output_file}')
    
    # 獲取所有工作表
    sheet_query = '''
    SELECT DISTINCT sheet_name 
    FROM complete_cell_data 
    WHERE file_name = ?
    ORDER BY sheet_name
    '''
    cursor.execute(sheet_query, (source_file,))
    sheets = [row[0] for row in cursor.fetchall()]
    
    print(f'📋 找到 {len(sheets)} 個工作表')
    
    # 創建新的工作簿
    wb = Workbook()
    wb.remove(wb.active)  # 移除預設工作表
    
    for sheet_name in sheets:
        print(f'  📄 處理工作表: {sheet_name}')
        
        # 創建工作表
        ws = wb.create_sheet(title=sheet_name)
        
        # 獲取該工作表的所有儲存格資料
        cell_query = '''
        SELECT cell_address, cell_value, cell_type, font_info, alignment_info, 
               fill_info, border_info, merge_range
        FROM complete_cell_data 
        WHERE file_name = ? AND sheet_name = ?
        ORDER BY row_index, column_index
        '''
        cursor.execute(cell_query, (source_file, sheet_name))
        cells = cursor.fetchall()
        
        processed_merges = set()
        
        # 先處理合併儲存格
        for cell_data in cells:
            cell_address, cell_value, cell_type, font_info, alignment_info, fill_info, border_info, merge_range = cell_data
            
            if merge_range and merge_range not in processed_merges:
                try:
                    ws.merge_cells(merge_range)
                    processed_merges.add(merge_range)
                except Exception as e:
                    print(f'    ⚠️ 合併儲存格失敗 {merge_range}: {e}')
        
        # 再處理儲存格內容和格式
        for cell_data in cells:
            cell_address, cell_value, cell_type, font_info, alignment_info, fill_info, border_info, merge_range = cell_data
            
            try:
                # 獲取儲存格
                cell = ws[cell_address]
                
                # 跳過合併儲存格的從屬儲存格
                if hasattr(cell, 'coordinate') and cell.coordinate != cell_address:
                    continue
                
                # 設定儲存格值 - 清空變數內容，保留固定內容
                if should_clear_cell_value(cell_value, cell_type):
                    cell.value = None  # 清空變數內容
                else:
                    cell.value = cell_value  # 保留固定內容
                
                # 應用格式
                apply_cell_formatting(cell, font_info, alignment_info, fill_info, border_info)
                
            except Exception as e:
                print(f'    ⚠️ 處理儲存格失敗 {cell_address}: {e}')
    
    # 儲存範本
    wb.save(output_file)
    print(f'✅ 監造範本已生成: {output_file}')
    
    conn.close()
    return output_file

def should_clear_cell_value(cell_value, cell_type):
    """判斷是否應該清空儲存格值"""
    if not cell_value:
        return False
    
    value_str = str(cell_value).strip()
    
    # 必須保留的固定標題和標籤（完整列表）
    fixed_content_patterns = [
        '公共工程監造報表',
        '工程名稱',
        '契約工期',
        '監造單位',
        '工地負責人',
        '監造人員',
        '工程進度',
        '品質管制',
        '安全衛生',
        '環境保護',
        '其他事項',
        '備註',
        '施工廠商',
        '工程地點',
        '開工日期',
        '預定完工日期',
        '契約金額',
        '累計進度',
        '本日進度',
        '工程概況',
        '材料設備',
        '人員配置',
        '機具設備',
        '施工方法',
        '品質檢驗',
        '安全措施',
        '環保措施',
        '缺失改善',
        '建議事項'
    ]
    
    # 完全匹配固定內容，必須保留
    for pattern in fixed_content_patterns:
        if value_str == pattern:
            return False
    
    # 清空明顯的變數內容
    if (
        # 包含具體日期的內容（如：填報日期： 113年02月01日(星期四)）
        ('年' in value_str and '月' in value_str and '日' in value_str) or
        # 包含天氣描述的內容（如：上午：晴天　　　下午：晴天）
        ('上午' in value_str and '下午' in value_str) or
        ('晴天' in value_str or '雨天' in value_str or '陰天' in value_str) or
        # 包含具體時間的內容
        ('填報日期：' in value_str and ('年' in value_str or '月' in value_str)) or
        # 純數字（但保留小於1的小數，可能是百分比）
        (value_str.replace('.', '').replace('-', '').isdigit() and len(value_str) > 0 and float(value_str) >= 1) or
        # 百分比
        '%' in value_str or
        # 人名（包含中文字符且長度適中，但不包含工程相關關鍵字）
        (len(value_str) <= 10 and any('\u4e00' <= char <= '\u9fff' for char in value_str) and 
         not any(keyword in value_str for keyword in ['工程', '監造', '報表', '日期', '進度', '品質', '安全', '環境', '契約', '廠商', '地點', '金額', '概況', '材料', '設備', '人員', '機具', '施工', '檢驗', '措施', '缺失', '建議']))
    ):
        return True
    
    return False

def apply_cell_formatting(cell, font_info, alignment_info, fill_info, border_info):
    """應用儲存格格式"""
    try:
        # 應用字體格式
        if font_info:
            font_data = json.loads(font_info) if isinstance(font_info, str) else font_info
            if isinstance(font_data, dict):
                cell.font = Font(
                    name=font_data.get('name', '新細明體'),
                    size=font_data.get('size', 11),
                    bold=font_data.get('bold', False),
                    italic=font_data.get('italic', False)
                )
        
        # 應用對齊格式
        if alignment_info:
            align_data = json.loads(alignment_info) if isinstance(alignment_info, str) else alignment_info
            if isinstance(align_data, dict):
                cell.alignment = Alignment(
                    horizontal=align_data.get('horizontal', 'general'),
                    vertical=align_data.get('vertical', 'bottom'),
                    wrap_text=align_data.get('wrap_text', False)
                )
        
        # 應用填充格式
        if fill_info:
            fill_data = json.loads(fill_info) if isinstance(fill_info, str) else fill_info
            if isinstance(fill_data, dict) and fill_data.get('fgColor'):
                cell.fill = PatternFill(
                    start_color=fill_data['fgColor'],
                    end_color=fill_data['fgColor'],
                    fill_type='solid'
                )
    
    except Exception as e:
        # 格式應用失敗時繼續處理
        pass

if __name__ == '__main__':
    generate_supervision_template_from_database()