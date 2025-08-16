#!/usr/bin/env python3
"""
監造/營造報表驗證系統
專門用於監造和營造報表的100%自我驗證功能
按照專案架構放置在 validation 模組中
"""

import sys
import os
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional

class SupervisionValidationSystem:
    """監造/營造報表100%驗證系統"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.setup_validation_tables()
    
    def setup_validation_tables(self):
        """設置驗證相關的資料庫表格"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 監造/營造報表驗證結果表
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS supervision_validation_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    validation_type TEXT NOT NULL,
                    total_records INTEGER,
                    matched_records INTEGER,
                    accuracy_percentage REAL,
                    validation_details TEXT,
                    validated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(file_name, report_type, validation_type)
                );
                """)
                
                conn.commit()
                print("✅ 監造/營造驗證資料庫表格已設置")
                
        except Exception as e:
            print(f"❌ 設置驗證表格失敗: {str(e)}")
    
    def validate_supervision_data_accuracy(self, original_data: Dict[str, Any], restored_data: Dict[str, Any], report_type: str) -> Dict[str, Any]:
        """驗證監造/營造資料的100%準確率"""
        print(f"  🔍 執行{report_type}100%準確率驗證...")
        
        validation_result = {
            'validation_time': datetime.now().isoformat(),
            'report_type': report_type,
            'total_accuracy': 0.0,
            'matched_records': 0,
            'total_records': 0,
            'mismatched_records': 0,
            'supervision_specific_checks': {},
            'detailed_mismatches': []
        }
        
        try:
            # 基本資料驗證
            orig_records = original_data.get('total_records', 0)
            rest_records = restored_data.get('total_records', 0)
            
            validation_result['total_records'] = orig_records
            
            if orig_records != rest_records:
                validation_result['detailed_mismatches'].append({
                    'type': 'record_count_mismatch',
                    'original': orig_records,
                    'restored': rest_records
                })
            
            # 工作表層級驗證
            orig_sheets = original_data.get('sheets', [])
            rest_sheets = restored_data.get('sheets', [])
            
            matched_records = 0
            total_checks = 0
            
            for i, (orig_sheet, rest_sheet) in enumerate(zip(orig_sheets, rest_sheets)):
                sheet_validation = self._validate_supervision_sheet(orig_sheet, rest_sheet, report_type)
                matched_records += sheet_validation['matched_items']
                total_checks += sheet_validation['total_items']
                
                if sheet_validation['mismatches']:
                    validation_result['detailed_mismatches'].extend(sheet_validation['mismatches'])
            
            # 計算總體準確率
            validation_result['matched_records'] = matched_records
            validation_result['mismatched_records'] = total_checks - matched_records
            
            if total_checks > 0:
                validation_result['total_accuracy'] = (matched_records / total_checks) * 100
            
            validation_result['is_perfect'] = validation_result['total_accuracy'] == 100.0
            
            print(f"    ✅ {report_type}驗證完成: {validation_result['total_accuracy']:.2f}% 準確率")
            
            return validation_result
            
        except Exception as e:
            print(f"    ❌ 驗證失敗: {str(e)}")
            validation_result['error'] = str(e)
            return validation_result
    
    def _validate_supervision_sheet(self, orig_sheet: Dict[str, Any], rest_sheet: Dict[str, Any], report_type: str) -> Dict[str, Any]:
        """驗證單個監造/營造工作表"""
        sheet_validation = {
            'sheet_name': orig_sheet['sheet_name'],
            'report_type': report_type,
            'total_items': 0,
            'matched_items': 0,
            'mismatches': []
        }
        
        # 比較基本結構
        if orig_sheet['sheet_name'] != rest_sheet['sheet_name']:
            sheet_validation['mismatches'].append({
                'type': 'sheet_name_mismatch',
                'original': orig_sheet['sheet_name'],
                'restored': rest_sheet['sheet_name']
            })
        
        # 比較儲存格資料
        orig_cells = {cell['address']: cell for cell in orig_sheet.get('cells', [])}
        rest_cells = {cell['address']: cell for cell in rest_sheet.get('cells', [])}
        
        for address, orig_cell in orig_cells.items():
            sheet_validation['total_items'] += 1
            
            if address not in rest_cells:
                sheet_validation['mismatches'].append({
                    'type': 'missing_cell',
                    'address': address,
                    'sheet': orig_sheet['sheet_name']
                })
                continue
            
            rest_cell = rest_cells[address]
            
            # 比較儲存格內容
            if self._compare_supervision_cell_content(orig_cell, rest_cell):
                sheet_validation['matched_items'] += 1
            else:
                sheet_validation['mismatches'].append({
                    'type': 'cell_content_mismatch',
                    'address': address,
                    'sheet': orig_sheet['sheet_name'],
                    'original_value': orig_cell.get('value'),
                    'restored_value': rest_cell.get('value')
                })
        
        return sheet_validation
    
    def _compare_supervision_cell_content(self, orig_cell: Dict[str, Any], rest_cell: Dict[str, Any]) -> bool:
        """比較監造/營造報表儲存格內容"""
        # 基本內容比較
        if orig_cell.get('value') != rest_cell.get('value'):
            return False
        
        # 格式比較（監造/營造報表格式很重要）
        format_attrs = ['font_info', 'fill_info', 'border_info', 'alignment_info']
        for attr in format_attrs:
            if orig_cell.get(attr) != rest_cell.get(attr):
                return False
        
        # 合併儲存格比較
        if orig_cell.get('is_merged') != rest_cell.get('is_merged'):
            return False
        
        return True
    
    def save_validation_results(self, filename: str, report_type: str, validation_result: Dict[str, Any]):
        """儲存監造/營造驗證結果"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                INSERT OR REPLACE INTO supervision_validation_results 
                (file_name, report_type, validation_type, total_records, matched_records, accuracy_percentage, validation_details)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    filename,
                    report_type,
                    '100_percent_accuracy',
                    validation_result.get('total_records', 0),
                    validation_result.get('matched_records', 0),
                    validation_result.get('total_accuracy', 0.0),
                    json.dumps(validation_result, ensure_ascii=False, indent=2)
                ))
                
                conn.commit()
                print(f"    ✅ {report_type}驗證結果已儲存")
                
        except Exception as e:
            print(f"    ❌ 儲存{report_type}驗證結果失敗: {str(e)}")