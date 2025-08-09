#!/usr/bin/env python3
"""
專案架構清理腳本
移動過時檔案到 legacy 目錄
"""

import os
import shutil
from pathlib import Path

def move_to_legacy():
    """移動過時檔案到 legacy 目錄"""
    
    # 定義要移動的檔案
    files_to_move = {
        'analysis': [
            'analyze_six_templates.py',
            'analyze_variable_cells.py', 
            'analyze_h5_content.py',
            'anomaly_template_strategy_analysis.py',
            'fixed_content_analyzer.py',
            'date_comparison_analyzer.py',
            'comprehensive_data_analysis.py',
            'verify_anomaly_date.py',
            'format_comparison_validator.py'
        ],
        'tests': [
            'test_template_filling.py',
            'test_real_data_filling.py',
            'complete_template_filling_test.py',
            'improve_filling_accuracy.py',
            'comprehensive_template_test.py'
        ],
        'builders': [
            'create_supervision_template.py',
            'create_real_blank_template.py',
            'generate_supervision_template_from_db.py'
        ],
        'checkers': [
            'check_template_details.py',
            'check_specific_issues.py',
            'check_a_xlsx.py',
            'validate_enhanced_template_analyzer.py'
        ],
        'mcp_experiments': [
            'mcp_tools_reality_check.py',
            'fix_mcp_toolbox.py',
            'mcp_project_tracking_system.py',
            'enhanced_mcp_toolbox.py',
            'complete_mcp_file_manager.py',
            'check_mcp_tracking.py'
        ],
        'executors': [
            'immediate_actions_executor.py',
            'correct_next_steps.py',
            'ai_constitution_executor.py',
            'correct_mcp_constitution_update.py',
            'mcp_enhanced_conversion_builder.py',
            'mcp_enhanced_project_development.py',
            'organize_legacy_files.py',
            'clean_old_data.py',
            'clear_data_keep_structure.py',
            'clean_duplicate_records.py'
        ],
        'docs': [
            'VARIABLE_FILLING_SPECIFICATION.md',
            'VARIABLE_FILLING_LOGIC.md',
            'TEMPLATE_VALIDATION_REPORT.md',
            'ENHANCED_TEMPLATE_ANALYZER_REPORT.md',
            'SYSTEM_ARCHITECTURE_UPDATE.md',
            'REALISTIC_ARCHITECTURE_DESIGN.md',
            'CLEANUP_REPORT.md'
        ]
    }
    
    moved_files = []
    not_found_files = []
    
    for category, files in files_to_move.items():
        category_path = Path(f'legacy/{category}')
        category_path.mkdir(exist_ok=True)
        
        for filename in files:
            source_path = Path(filename)
            if source_path.exists():
                try:
                    destination_path = category_path / filename
                    shutil.move(str(source_path), str(destination_path))
                    moved_files.append(f'{filename} -> legacy/{category}/')
                    print(f'✅ 移動: {filename} -> legacy/{category}/')
                except Exception as e:
                    print(f'❌ 移動失敗: {filename} - {e}')
            else:
                not_found_files.append(filename)
                print(f'⚠️ 檔案不存在: {filename}')
    
    # 生成清理報告
    with open('CLEANUP_EXECUTION_REPORT.md', 'w', encoding='utf-8') as f:
        f.write('# 🧹 專案清理執行報告\n\n')
        f.write(f'**執行時間**: {Path().cwd()}\n')
        f.write(f'**移動檔案數**: {len(moved_files)}\n')
        f.write(f'**未找到檔案數**: {len(not_found_files)}\n\n')
        
        f.write('## ✅ 成功移動的檔案\n\n')
        for file_move in moved_files:
            f.write(f'- {file_move}\n')
        
        f.write('\n## ⚠️ 未找到的檔案\n\n')
        for file_not_found in not_found_files:
            f.write(f'- {file_not_found}\n')
        
        f.write('\n## 📁 Legacy 目錄結構\n\n')
        f.write('```\n')
        f.write('legacy/\n')
        for category in files_to_move.keys():
            f.write(f'├── {category}/\n')
            category_path = Path(f'legacy/{category}')
            if category_path.exists():
                for file in category_path.iterdir():
                    if file.is_file():
                        f.write(f'│   └── {file.name}\n')
        f.write('```\n')
    
    print(f'\n📊 清理完成:')
    print(f'  ✅ 移動檔案: {len(moved_files)} 個')
    print(f'  ⚠️ 未找到: {len(not_found_files)} 個')
    print(f'  📄 報告已生成: CLEANUP_EXECUTION_REPORT.md')

if __name__ == '__main__':
    print('🧹 開始專案架構清理...')
    move_to_legacy()
    print('🎉 清理完成!')