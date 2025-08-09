#!/usr/bin/env python3
"""
基於資料庫詳細分析的固定/變數內容判斷規則
"""

def create_detailed_content_rules():
    """基於實際資料庫分析建立精確的內容判斷規則"""
    
    # 1. 完全固定的內容（100%一致，必須保留）
    absolutely_fixed_content = {
        'A1': '公共工程監造報表',  # 🔥 修正：A1標題必須保留
        'A2': '表報編號：',
        'A3': '本日天氣：',
        'A4': '工程名稱',
        'A5': '契約工期',
        'A6': '契約變更次數',
        'A7': '預定進度(%)',
        'A8': '一、工程進行情況(含約定之重要施工項目及數量)：',
        'A9': '施工項目',
        'B4': '海軍馬祖基地指揮部住辦大樓新建工程',
        # B6已移除：契約變更次數是變數，會隨契約變更累積
        'C5': '開工日期',
        'C6': '工期展延天數',
        'C7': '實際進度(%)',  # 🔥 修正：這是標題，不是數值
        'D5': '110年12月14日',
        'E9': '單位',
        'F5': '預定完工日期',
        'F6': '契約金額',
        'F9': '契約數量',
        # H5已移除：預定完工日期是變數，會隨契約變更而改變
        'H6': '原契約：',
        'H7': '變更後契約：',
        'H9': '本日完成數量',
        'I9': '累計完成數量'
    }
    
    # 2. 高變化內容（變數內容，必須清空）
    definitely_variable_content = {
        'G3': '填報日期',  # 每天都不同
        'B7': '實際進度數值',  # 每天都在變化（注意：C7是標題，B7是數值）
        'D7': '實際進度數值',  # 每天都在變化（與B7相同）
        'A10': '施工項目描述',  # 每天的施工內容不同
        'B3': '天氣描述',  # 每天天氣不同
        'B5': '契約工期天數',  # 可能因契約變更而變化
        'D6': '工期展延天數',  # 根據實際情況計算
        'F10': '契約數量',  # 從契約資料填入
        'H5': '預定完工日期',  # 🔥 修正：會隨契約變更而改變
        'H10': '本日完成數量',  # 每日不同
        'I10': '累計完成數量',  # 累計計算
        'I7': '預定進度百分比',  # 🔥 新增：根據工程計劃計算
        'B6': '契約變更次數',  # 🔥 新增：會隨契約變更累積
        'J5': '待確認欄位'  # 🔥 新增：需確認具體含義
    }
    
    # 3. 中等變化內容的具體判斷規則
    medium_variation_rules = {
        # 已在definitely_variable_content中定義的不需要重複
        'A34': 'keep',  # 說明文字 - 固定
        'A33': 'keep',  # 說明文字 - 固定
        'A32': 'keep',  # 說明文字 - 固定
        'A31': 'keep',  # 說明文字 - 固定
        'A30': 'keep',  # 監造單位簽章 - 固定
        'A26': 'clear', # 其他事項 - 變數
        'A22': 'clear'  # 安全衛生事項 - 變數
    }
    
    return absolutely_fixed_content, definitely_variable_content, medium_variation_rules

def is_content_fixed_by_analysis(cell_address: str, cell_value: str) -> bool:
    """基於詳細分析判斷內容是否為固定內容"""
    
    absolutely_fixed, definitely_variable, medium_rules = create_detailed_content_rules()
    
    # 1. 檢查是否為絕對固定內容
    if cell_address in absolutely_fixed:
        expected_value = absolutely_fixed[cell_address]
        return str(cell_value).strip() == expected_value
    
    # 2. 檢查是否為絕對變數內容
    if cell_address in definitely_variable:
        return False
    
    # 3. 檢查中等變化內容的規則
    if cell_address in medium_rules:
        return medium_rules[cell_address] == 'keep'
    
    # 4. 對於未分析的內容，使用保守策略
    value_str = str(cell_value).strip()
    
    # 保留標籤格式
    if value_str.endswith('：') or value_str.endswith(':'):
        return True
    
    # 保留短的標籤文字
    if len(value_str) <= 6 and not any(char.isdigit() for char in value_str):
        return True
    
    # 保留說明文字
    if value_str.startswith(('註：', '注：', '說明：')):
        return True
    
    # 其他情況保守處理
    return False