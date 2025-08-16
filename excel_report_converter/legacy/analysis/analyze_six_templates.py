#!/usr/bin/env python3
"""
分析六種真實報表範本
重點：日報表需要快照機制，週報月報變化少
"""

import pandas as pd
import os
from pathlib import Path
import json

def analyze_six_templates():
    """分析六種真實報表範本"""
    
    print("🔍 分析六種真實報表範本")
    print("=" * 60)
    
    # 真實檔案路徑
    template_files = {
        "監造日報": "file_convert/監造日周月報表/監造日報表/2023-11-01~2023-11-30(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "營造日報": "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx",
        "監造週報": None,  # 需要找到實際檔案
        "營造週報": None,  # 需要找到實際檔案
        "監造月報": None,  # 需要找到實際檔案
        "營造月報": None   # 需要找到實際檔案
    }
    
    # 搜尋週報月報檔案
    print("\n🔍 搜尋週報月報檔案...")
    template_files.update(find_weekly_monthly_files())
    
    templates = {}
    
    # 分析每種範本
    for report_type, file_path in template_files.items():
        print(f"\n📋 分析 {report_type}...")
        
        if file_path and os.path.exists(file_path):
            template = analyze_single_template(file_path, report_type)
            templates[report_type] = template
            print(f"✅ {report_type} 範本分析完成")
        else:
            print(f"❌ {report_type} 檔案不存在: {file_path}")
            templates[report_type] = None
    
    # 重點分析：日報表的變化特徵
    print(f"\n🎯 重點分析：日報表變化特徵")
    if templates.get("監造日報") and templates.get("營造日報"):
        analyze_daily_report_variations(templates["監造日報"], templates["營造日報"])
    
    # 分析週報月報的穩定性
    print(f"\n📊 分析週報月報的穩定性")
    analyze_weekly_monthly_stability(templates)
    
    # 儲存範本
    template_file = "templates/six_report_templates.json"
    os.makedirs("templates", exist_ok=True)
    
    with open(template_file, 'w', encoding='utf-8') as f:
        json.dump(templates, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n💾 六種範本已儲存至: {template_file}")
    
    return templates

def find_weekly_monthly_files():
    """搜尋週報月報檔案"""
    found_files = {}
    
    # 搜尋監造週報月報
    supervision_base = Path("file_convert/監造日周月報表")
    if supervision_base.exists():
        # 週報
        weekly_dirs = list(supervision_base.glob("*週報*"))
        if weekly_dirs:
            weekly_files = list(weekly_dirs[0].glob("**/*.xlsx"))
            if weekly_files:
                found_files["監造週報"] = str(weekly_files[0])
                print(f"  找到監造週報: {weekly_files[0].name}")
        
        # 月報
        monthly_dirs = list(supervision_base.glob("*月報*"))
        if monthly_dirs:
            monthly_files = list(monthly_dirs[0].glob("**/*.xlsx"))
            if monthly_files:
                found_files["監造月報"] = str(monthly_files[0])
                print(f"  找到監造月報: {monthly_files[0].name}")
    
    # 搜尋營造週報月報
    construction_base = Path("file_convert/營造日周月報表")
    if construction_base.exists():
        # 週報
        weekly_dirs = list(construction_base.glob("*週報*"))
        if weekly_dirs:
            weekly_files = list(weekly_dirs[0].glob("**/*.xlsx"))
            if weekly_files:
                found_files["營造週報"] = str(weekly_files[0])
                print(f"  找到營造週報: {weekly_files[0].name}")
        
        # 月報
        monthly_dirs = list(construction_base.glob("*月報*"))
        if monthly_dirs:
            monthly_files = list(monthly_dirs[0].glob("**/*.xlsx"))
            if monthly_files:
                found_files["營造月報"] = str(monthly_files[0])
                print(f"  找到營造月報: {monthly_files[0].name}")
    
    return found_files

def analyze_single_template(file_path: str, report_type: str) -> dict:
    """分析單一範本"""
    
    try:
        workbook = pd.ExcelFile(file_path)
        sheet_names = workbook.sheet_names
        
        # 選擇分析的工作表
        if "日報" in report_type:
            # 日報：分析第一個工作表
            sample_sheet = sheet_names[0]
        else:
            # 週報月報：通常只有一個主要工作表
            sample_sheet = sheet_names[0]
        
        df = pd.read_excel(file_path, sheet_name=sample_sheet)
        
        print(f"  📄 分析工作表: {sample_sheet}")
        print(f"  📏 大小: {len(df)} 行 x {len(df.columns)} 列")
        
        # 建立範本結構
        template = {
            'file_path': file_path,
            'report_type': report_type,
            'sheet_count': len(sheet_names),
            'sample_sheet': sample_sheet,
            'dimensions': {
                'rows': len(df),
                'columns': len(df.columns)
            },
            'structure_signature': create_structure_signature(df),
            'key_identifiers': extract_key_identifiers(df, report_type),
            'data_input_areas': identify_data_areas(df),
            'fixed_structure': identify_fixed_structure(df),
            'variation_potential': assess_variation_potential(report_type)
        }
        
        return template
        
    except Exception as e:
        print(f"  ❌ 分析失敗: {str(e)}")
        return {}

def create_structure_signature(df: pd.DataFrame) -> str:
    """創建結構簽名"""
    # 基於前10行的結構創建簽名
    signature_parts = []
    
    for idx in range(min(10, len(df))):
        row = df.iloc[idx]
        non_empty_count = sum(1 for val in row if pd.notna(val) and str(val).strip())
        signature_parts.append(str(non_empty_count))
    
    return "-".join(signature_parts)

def extract_key_identifiers(df: pd.DataFrame, report_type: str) -> list:
    """提取關鍵識別特徵"""
    content = df.to_string()
    identifiers = []
    
    # 基於報表類型的關鍵識別特徵
    if "監造" in report_type:
        supervision_features = [
            '公共工程監造報表', '監造報表', '監造工程師', 
            '品質管制', '施工查核', '監造意見'
        ]
        for feature in supervision_features:
            if feature in content:
                identifiers.append({
                    'type': 'supervision_identifier',
                    'feature': feature,
                    'weight': 10 if feature == '公共工程監造報表' else 5
                })
    
    elif "營造" in report_type:
        construction_features = [
            '建築物施工日誌', '施工日誌', '承攬廠商名稱',
            '依施工計畫書執行', '營造廠', '施工計畫'
        ]
        for feature in construction_features:
            if feature in content:
                identifiers.append({
                    'type': 'construction_identifier',
                    'feature': feature,
                    'weight': 10 if feature == '建築物施工日誌' else 5
                })
    
    return identifiers

def identify_data_areas(df: pd.DataFrame) -> list:
    """識別數據填入區域"""
    data_areas = []
    
    # 尋找包含數字或可變內容的區域
    for idx, row in df.iterrows():
        for col_idx, value in enumerate(row):
            if pd.notna(value):
                str_val = str(value).strip()
                # 識別可能的數據區域
                if (str_val.replace('.', '').replace('-', '').isdigit() or 
                    '完成' in str_val or '進度' in str_val or '數量' in str_val):
                    data_areas.append({
                        'row': idx,
                        'column': col_idx,
                        'type': 'numeric_data' if str_val.replace('.', '').isdigit() else 'text_data',
                        'sample_value': str_val
                    })
    
    return data_areas[:20]  # 限制數量

def identify_fixed_structure(df: pd.DataFrame) -> list:
    """識別固定結構"""
    fixed_elements = []
    
    # 前10行通常是固定結構
    for idx in range(min(10, len(df))):
        row = df.iloc[idx]
        for col_idx, value in enumerate(row):
            if pd.notna(value):
                str_val = str(value).strip()
                # 識別標籤性質的固定內容
                if ('：' in str_val or ':' in str_val or 
                    str_val in ['工程名稱', '契約工期', '開工日期', '完工日期']):
                    fixed_elements.append({
                        'row': idx,
                        'column': col_idx,
                        'content': str_val,
                        'type': 'label'
                    })
    
    return fixed_elements

def assess_variation_potential(report_type: str) -> dict:
    """評估變化潛力"""
    if "日報" in report_type:
        return {
            'level': 'high',
            'reasons': ['多工作表結構', '每日數據變化', '施工項目變動'],
            'snapshot_required': True
        }
    elif "週報" in report_type:
        return {
            'level': 'medium',
            'reasons': ['週期性匯總', '結構相對穩定'],
            'snapshot_required': False
        }
    else:  # 月報
        return {
            'level': 'low',
            'reasons': ['月度匯總', '結構最穩定'],
            'snapshot_required': False
        }

def analyze_daily_report_variations(supervision_daily, construction_daily):
    """分析日報表的變化特徵"""
    print("  🔍 日報表變化分析:")
    
    if supervision_daily and construction_daily:
        sup_sig = supervision_daily.get('structure_signature', '')
        con_sig = construction_daily.get('structure_signature', '')
        
        print(f"    監造日報結構簽名: {sup_sig}")
        print(f"    營造日報結構簽名: {con_sig}")
        print(f"    結構差異: {'顯著' if sup_sig != con_sig else '相似'}")
        
        # 分析數據區域差異
        sup_data_areas = len(supervision_daily.get('data_input_areas', []))
        con_data_areas = len(construction_daily.get('data_input_areas', []))
        
        print(f"    監造日報數據區域: {sup_data_areas} 個")
        print(f"    營造日報數據區域: {con_data_areas} 個")
        print(f"    🎯 日報表需要快照機制來處理結構變化")

def analyze_weekly_monthly_stability(templates):
    """分析週報月報的穩定性"""
    
    weekly_monthly = {k: v for k, v in templates.items() 
                     if v and ("週報" in k or "月報" in k)}
    
    if weekly_monthly:
        print("  📊 週報月報穩定性分析:")
        for report_type, template in weekly_monthly.items():
            variation = template.get('variation_potential', {})
            print(f"    {report_type}: {variation.get('level', 'unknown')} 變化潛力")
            print(f"      原因: {', '.join(variation.get('reasons', []))}")
            print(f"      需要快照: {'是' if variation.get('snapshot_required') else '否'}")
    else:
        print("  ⚠️ 未找到週報月報檔案")

if __name__ == '__main__':
    templates = analyze_six_templates()
    
    print(f"\n🎯 分析總結:")
    found_count = sum(1 for t in templates.values() if t)
    print(f"  成功分析: {found_count}/6 種範本")
    
    # 重點提醒
    daily_templates = {k: v for k, v in templates.items() if v and "日報" in k}
    if len(daily_templates) == 2:
        print(f"  ✅ 日報表範本完整 (需要快照機制)")
    
    weekly_monthly_templates = {k: v for k, v in templates.items() 
                               if v and ("週報" in k or "月報" in k)}
    print(f"  📊 週報月報範本: {len(weekly_monthly_templates)}/4 (變化少，舊程式可處理)")