#!/usr/bin/env python3
"""
執行完整的監造營造轉換管道
整合所有已完成的組件
"""

import sys
import os
import json
from datetime import datetime
from pathlib import Path

sys.path.append('src')

# 導入核心組件
from src.template_converter.core_converter import TemplateBasedConverter
from src.template_converter.data_models import ConversionConfig

def execute_full_conversion_pipeline():
    """執行完整的轉換管道"""
    
    print("🚀 執行完整的監造營造轉換管道")
    print("=" * 60)
    
    # 1. 初始化轉換器
    print("🔧 Step 1: 初始化轉換器")
    config = ConversionConfig()
    converter = TemplateBasedConverter(config)
    
    # 2. 尋找營造報表檔案
    print("📁 Step 2: 尋找營造報表檔案")
    construction_files = find_construction_files()
    print(f"  📊 找到 {len(construction_files)} 個營造報表檔案")
    
    if not construction_files:
        print("⚠️ 沒有找到營造報表檔案，建立測試檔案")
        construction_files = create_test_files()
    
    # 3. 批量轉換
    print("🔄 Step 3: 執行批量轉換")
    conversion_results = []
    
    for i, file_path in enumerate(construction_files[:5], 1):  # 限制前5個檔案
        print(f"\n📄 [{i}/{min(5, len(construction_files))}] 轉換: {Path(file_path).name}")
        
        try:
            result = converter.convert_construction_to_supervision(file_path)
            conversion_results.append(result)
            
            if result.success:
                print(f"  ✅ 成功 - 品質: {result.quality_score:.1%}")
            else:
                print(f"  ❌ 失敗: {result.error_message}")
                
        except Exception as e:
            print(f"  ❌ 異常: {str(e)}")
    
    # 4. 生成轉換報告
    print("\n📊 Step 4: 生成轉換報告")
    report = generate_conversion_report(conversion_results)
    
    # 5. 儲存結果
    print("💾 Step 5: 儲存結果")
    save_conversion_results(report)
    
    print("\n" + "=" * 60)
    print("🎉 轉換管道執行完成！")
    
    return report

def find_construction_files():
    """尋找營造報表檔案"""
    
    construction_dirs = [
        "file_convert/營造日周月報表/日報表",
        "file_convert/營造日周月報表",
        "file_convert"
    ]
    
    files = []
    for dir_path in construction_dirs:
        if os.path.exists(dir_path):
            path_obj = Path(dir_path)
            excel_files = list(path_obj.glob("**/*.xlsx")) + list(path_obj.glob("**/*.xls"))
            files.extend([str(f) for f in excel_files if '_write' in f.name])
            
            if files:
                print(f"  📁 在 {dir_path} 找到 {len(files)} 個檔案")
                break
    
    return files

def create_test_files():
    """建立測試檔案"""
    
    import pandas as pd
    
    test_dir = "temp_test_files"
    os.makedirs(test_dir, exist_ok=True)
    
    # 建立3個測試營造報表
    test_files = []
    
    for i in range(1, 4):
        test_data = {
            '項目': [
                '工程名稱', '承攬廠商名稱', '填報日期', '工程地點', 
                '施工內容', '施工進度', '品質檢查', '安全措施'
            ],
            '內容': [
                f'測試工程專案 {i}',
                f'測試營造公司 {i}',
                f'2024/02/{i:02d}',
                f'測試地點 {i}',
                f'混凝土澆置作業 {i}',
                f'{i*30}% 完成',
                '品質良好',
                '安全措施完備'
            ]
        }
        
        df = pd.DataFrame(test_data)
        file_path = os.path.join(test_dir, f"test_construction_{i}_write.xlsx")
        df.to_excel(file_path, index=False)
        test_files.append(file_path)
        
        print(f"  📄 建立測試檔案: {Path(file_path).name}")
    
    return test_files

def generate_conversion_report(conversion_results):
    """生成轉換報告"""
    
    successful = [r for r in conversion_results if r.success]
    failed = [r for r in conversion_results if not r.success]
    
    report = {
        'conversion_summary': {
            'total_files': len(conversion_results),
            'successful': len(successful),
            'failed': len(failed),
            'success_rate': len(successful) / len(conversion_results) * 100 if conversion_results else 0,
            'timestamp': datetime.now().isoformat()
        },
        'performance_metrics': {
            'average_processing_time': sum(r.processing_time for r in successful) / len(successful) if successful else 0,
            'average_quality_score': sum(r.quality_score for r in successful) / len(successful) if successful else 0,
            'total_replacements': sum(r.replacements_made for r in successful)
        },
        'detailed_results': []
    }
    
    # 詳細結果
    for result in conversion_results:
        detail = {
            'input_file': Path(result.input_file).name,
            'success': result.success,
            'processing_time': result.processing_time,
            'quality_score': result.quality_score,
            'replacements_made': result.replacements_made
        }
        
        if result.success:
            detail['output_file'] = Path(result.output_file).name if result.output_file else None
        else:
            detail['error_message'] = result.error_message
        
        report['detailed_results'].append(detail)
    
    return report

def save_conversion_results(report):
    """儲存轉換結果"""
    
    # 儲存JSON報告
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    report_path = os.path.join(output_dir, "conversion_pipeline_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"  📊 轉換報告已儲存: {report_path}")
    
    # 顯示摘要
    summary = report['conversion_summary']
    metrics = report['performance_metrics']
    
    print(f"\n📋 轉換摘要:")
    print(f"  📊 總檔案數: {summary['total_files']}")
    print(f"  ✅ 成功: {summary['successful']}")
    print(f"  ❌ 失敗: {summary['failed']}")
    print(f"  📈 成功率: {summary['success_rate']:.1f}%")
    print(f"  ⏱️ 平均處理時間: {metrics['average_processing_time']:.2f}秒")
    print(f"  📊 平均品質分數: {metrics['average_quality_score']:.1%}")
    print(f"  🔄 總替換次數: {metrics['total_replacements']}")

def cleanup_test_files():
    """清理測試檔案"""
    
    test_dir = "temp_test_files"
    if os.path.exists(test_dir):
        import shutil
        shutil.rmtree(test_dir)
        print(f"🧹 已清理測試檔案目錄: {test_dir}")

if __name__ == '__main__':
    try:
        report = execute_full_conversion_pipeline()
        
        # 清理測試檔案
        cleanup_test_files()
        
        print(f"\n🎯 管道執行完成，成功率: {report['conversion_summary']['success_rate']:.1f}%")
        
    except Exception as e:
        print(f"❌ 管道執行失敗: {e}")
        import traceback
        traceback.print_exc()