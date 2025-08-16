#!/usr/bin/env python3
"""
分析真實的監造和營造日報表，建立範本識別系統
"""

import pandas as pd
import os
from pathlib import Path
import json

def analyze_real_templates():
    """分析真實檔案建立範本"""
    
    print("🔍 分析真實檔案建立範本識別系統")
    print("=" * 60)
    
    # 真實檔案路徑
    supervision_file = "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    construction_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    templates = {}
    
    # 分析監造日報表
    print("\n📋 分析監造日報表...")
    if os.path.exists(supervision_file):
        supervision_template = analyze_single_file(supervision_file, "監造日報")
        templates["監造日報"] = supervision_template
        print(f"✅ 監造日報範本分析完成")
    else:
        print(f"❌ 監造日報檔案不存在: {supervision_file}")
    
    # 分析營造日報表
    print("\n🏗️ 分析營造日報表...")
    if os.path.exists(construction_file):
        construction_template = analyze_single_file(construction_file, "營造日報")
        templates["營造日報"] = construction_template
        print(f"✅ 營造日報範本分析完成")
    else:
        print(f"❌ 營造日報檔案不存在: {construction_file}")
    
    # 比較兩個範本的差異
    if len(templates) == 2:
        print("\n🔍 範本差異分析:")
        compare_templates(templates["監造日報"], templates["營造日報"])
    
    # 儲存範本
    template_file = "templates/daily_report_templates.json"
    os.makedirs("templates", exist_ok=True)
    
    with open(template_file, 'w', encoding='utf-8') as f:
        json.dump(templates, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n💾 範本已儲存至: {template_file}")
    
    return templates

def analyze_single_file(file_path: str, report_type: str) -> dict:
    """分析單一檔案的範本特徵"""
    
    try:
        # 讀取Excel檔案
        workbook = pd.ExcelFile(file_path)
        sheet_names = workbook.sheet_names
        
        print(f"  📊 檔案: {Path(file_path).name}")
        print(f"  📋 工作表數量: {len(sheet_names)}")
        
        # 分析第一個工作表作為範本
        first_sheet = sheet_names[0]
        df = pd.read_excel(file_path, sheet_name=first_sheet)
        
        print(f"  📄 分析工作表: {first_sheet}")
        print(f"  📏 大小: {len(df)} 行 x {len(df.columns)} 列")
        
        # 提取範本特徵
        template = {
            'file_path': file_path,
            'report_type': report_type,
            'sheet_count': len(sheet_names),
            'sample_sheet': first_sheet,
            'dimensions': {
                'rows': len(df),
                'columns': len(df.columns)
            },
            'column_names': list(df.columns),
            'header_structure': {},
            'key_fields': {},
            'content_patterns': [],
            'unique_identifiers': []
        }
        
        # 分析前10行的結構
        header_df = df.head(10)
        
        # 提取關鍵欄位和內容
        for idx, row in header_df.iterrows():
            row_content = []
            for col_idx, value in enumerate(row):
                if pd.notna(value) and str(value).strip():
                    content = str(value).strip()
                    row_content.append({
                        'column': col_idx,
                        'column_name': df.columns[col_idx],
                        'content': content
                    })
            
            if row_content:
                template['header_structure'][f'row_{idx}'] = row_content
        
        # 識別關鍵字段
        all_text = df.to_string().lower()
        
        # 監造特有關鍵字
        supervision_keywords = [
            '監造', '監工', '督導', '檢查', '品質管制', '施工查核', 
            '監造報表', '監造工程師', '品質檢驗'
        ]
        
        # 營造特有關鍵字
        construction_keywords = [
            '營造', '施工', '工程進度', '實際進度', '預定進度', 
            '施工日誌', '營造廠', '承包商', '施工計畫'
        ]
        
        # 通用關鍵字
        common_keywords = [
            '工程名稱', '契約工期', '天氣', '工作內容', '施工項目',
            '完工日期', '開工日期', '契約金額'
        ]
        
        # 檢查關鍵字出現情況
        template['key_fields'] = {
            'supervision_keywords': [kw for kw in supervision_keywords if kw in all_text],
            'construction_keywords': [kw for kw in construction_keywords if kw in all_text],
            'common_keywords': [kw for kw in common_keywords if kw in all_text]
        }
        
        # 分析內容模式
        template['content_patterns'] = analyze_content_patterns(df)
        
        # 識別唯一標識符
        template['unique_identifiers'] = identify_unique_features(df, report_type)
        
        return template
        
    except Exception as e:
        print(f"  ❌ 分析失敗: {str(e)}")
        return {}

def analyze_content_patterns(df: pd.DataFrame) -> list:
    """分析內容模式"""
    patterns = []
    
    # 檢查表格結構模式
    for idx, row in df.head(15).iterrows():
        row_pattern = {
            'row_index': idx,
            'non_empty_cells': 0,
            'pattern_type': 'unknown'
        }
        
        for value in row:
            if pd.notna(value) and str(value).strip():
                row_pattern['non_empty_cells'] += 1
        
        # 判斷行的類型
        first_cell = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else ""
        
        if '：' in first_cell or ':' in first_cell:
            row_pattern['pattern_type'] = 'label_value'
        elif row_pattern['non_empty_cells'] > 5:
            row_pattern['pattern_type'] = 'data_row'
        elif row_pattern['non_empty_cells'] == 1:
            row_pattern['pattern_type'] = 'title_or_header'
        
        patterns.append(row_pattern)
    
    return patterns

def identify_unique_features(df: pd.DataFrame, report_type: str) -> list:
    """識別唯一特徵"""
    features = []
    
    # 轉換為字符串進行分析
    content = df.to_string()
    
    # 監造報表特有特徵
    if report_type == "監造日報":
        supervision_features = [
            '公共工程監造報表',
            '監造工程師',
            '品質管制',
            '施工查核',
            '監造意見'
        ]
        
        for feature in supervision_features:
            if feature in content:
                features.append({
                    'type': 'supervision_specific',
                    'feature': feature,
                    'confidence': 0.9
                })
    
    # 營造報表特有特徵
    elif report_type == "營造日報":
        construction_features = [
            '營造廠',
            '施工日誌',
            '實際進度',
            '預定進度',
            '施工計畫'
        ]
        
        for feature in construction_features:
            if feature in content:
                features.append({
                    'type': 'construction_specific',
                    'feature': feature,
                    'confidence': 0.9
                })
    
    return features

def compare_templates(supervision_template: dict, construction_template: dict):
    """比較兩個範本的差異"""
    
    print("  📊 結構差異:")
    print(f"    監造日報: {supervision_template['dimensions']['rows']}行 x {supervision_template['dimensions']['columns']}列")
    print(f"    營造日報: {construction_template['dimensions']['rows']}行 x {construction_template['dimensions']['columns']}列")
    
    print("\n  🔍 關鍵字差異:")
    sup_keywords = set(supervision_template['key_fields']['supervision_keywords'])
    con_keywords = set(construction_template['key_fields']['construction_keywords'])
    
    print(f"    監造特有關鍵字: {sup_keywords}")
    print(f"    營造特有關鍵字: {con_keywords}")
    
    print("\n  🎯 唯一特徵:")
    print(f"    監造日報特徵數: {len(supervision_template['unique_identifiers'])}")
    print(f"    營造日報特徵數: {len(construction_template['unique_identifiers'])}")
    
    # 分析欄位結構差異
    sup_cols = len(supervision_template['column_names'])
    con_cols = len(construction_template['column_names'])
    
    print(f"\n  📋 欄位差異:")
    print(f"    監造日報欄位數: {sup_cols}")
    print(f"    營造日報欄位數: {con_cols}")
    print(f"    欄位數差異: {abs(sup_cols - con_cols)}")

if __name__ == '__main__':
    templates = analyze_real_templates()
    
    if templates:
        print(f"\n🎯 範本分析完成，共建立 {len(templates)} 個範本")
        for template_name in templates.keys():
            print(f"  ✅ {template_name}")
    else:
        print("❌ 範本分析失敗")