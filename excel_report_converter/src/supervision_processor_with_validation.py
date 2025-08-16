#!/usr/bin/env python3
"""
監造報表處理器 - 添加100%自我驗證功能
基於現有的 supervision_report_processor_v2.py，添加完整的驗證流程

功能：
1. 保留所有原有的監造/營造報表處理邏輯
2. 添加100%自我驗證：讀取 >> 資料庫 >> 還原 >> 驗證
3. 支援監造日報、週報、月報
4. 支援營造日報、週報、月報
"""

import sys
import os
import json
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime, date
from typing import Dict, List, Any, Optional
import hashlib
import re
import calendar

# 添加路徑
sys.path.append('.')
sys.path.append('..')
sys.path.append('MCP_Toolbox')
sys.path.append('src')

from database.database_manager import DatabaseManager
from input_layer.enhanced_excel_parser import EnhancedExcelParser
from input_layer.supervision_report_parser import SupervisionReportParser

class SupervisionProcessorWithValidation:
    """監造報表處理器 - 具備100%自我驗證功能"""
    
    def __init__(self, db_path: str = r"excel_reports.db"):
        self.db_manager = DatabaseManager(db_path)
        self.excel_parser = EnhancedExcelParser()
        self.supervision_parser = SupervisionReportParser()
        self.db_path = db_path
        
        # 監造/營造報表類型定義
        self.report_types = {
            'supervision': ['監造日報', '監造週報', '監造月報'],
            'construction': ['營造日報', '營造週報', '營造月報']
        }
        
        # 設置驗證結果表
        self.setup_validation_tables()
        
        print(f"🏗️ 監造/營造報表處理器 (含100%驗證) 已初始化")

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
                
                # 原始資料快照表 (用於驗證比較)
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS supervision_data_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    original_data TEXT,
                    snapshot_hash TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """)
                
                conn.commit()
                print("✅ 驗證資料庫表格已設置")
                
        except Exception as e:
            print(f"❌ 設置驗證表格失敗: {str(e)}")

    def process_supervision_file_with_validation(self, file_path: str) -> Dict[str, Any]:
        """處理單個監造/營造報表檔案 - 含100%自我驗證"""
        print(f"\n🔍 開始100%驗證處理: {os.path.basename(file_path)}")
        print("=" * 60)
        
        filename = os.path.basename(file_path)
        
        try:
            # 步驟1: 判斷報表類型
            report_type = self.determine_supervision_type(file_path, filename)
            print(f"📋 報表類型: {report_type}")
            
            # 步驟2: 讀取原始資料
            print("📖 步驟1: 讀取原始監造/營造報表資料")
            original_data = self.read_original_supervision_data(file_path, report_type)
            if not original_data.get('success'):
                return {'success': False, 'error': '讀取原始資料失敗', 'step': 1}
            
            # 步驟3: 儲存到資料庫
            print("💾 步驟2: 儲存監造/營造資料到資料庫")
            save_success = self.save_supervision_data_to_db(original_data, report_type)
            if not save_success:
                return {'success': False, 'error': '儲存到資料庫失敗', 'step': 2}
            
            # 步驟4: 從資料庫還原
            print("🔄 步驟3: 從資料庫還原監造/營造資料")
            restored_data = self.restore_supervision_data_from_db(filename, report_type)
            if not restored_data.get('success'):
                return {'success': False, 'error': '從資料庫還原失敗', 'step': 3}
            
            # 步驟5: 100%驗證
            print("✅ 步驟4: 執行100%準確率驗證")
            validation_result = self.validate_supervision_data_accuracy(original_data, restored_data, report_type)
            
            # 步驟6: 儲存驗證結果
            print("📊 步驟5: 儲存驗證結果")
            self.save_supervision_validation_results(filename, report_type, validation_result)
            
            # 生成最終報告
            final_report = {
                'success': True,
                'filename': filename,
                'report_type': report_type,
                'validation_time': datetime.now().isoformat(),
                'original_stats': {
                    'total_records': original_data.get('total_records', 0),
                    'total_sheets': len(original_data.get('sheets', []))
                },
                'restored_stats': {
                    'total_records': restored_data.get('total_records', 0),
                    'total_sheets': len(restored_data.get('sheets', []))
                },
                'validation_result': validation_result
            }
            
            # 顯示結果
            self.print_supervision_validation_summary(final_report)
            
            return final_report
            
        except Exception as e:
            print(f"❌ 處理失敗: {str(e)}")
            return {'success': False, 'error': str(e)}

    def determine_supervision_type(self, file_path: str, filename: str) -> str:
        """判斷監造/營造報表類型 - 基於現有邏輯"""
        filename_lower = filename.lower()
        
        # 基於路徑判斷
        if '/營造日周月報表/' in file_path or '\\營造日周月報表\\' in file_path:
            if '/日報表/' in file_path or '\\日報表\\' in file_path:
                return '營造日報'
            elif '/週報表/' in file_path or '\\週報表\\' in file_path:
                return '營造週報'
            elif '/月報表/' in file_path or '\\月報表\\' in file_path:
                return '營造月報'
            else:
                return '營造日報'
        
        elif '/監造日周月報表/' in file_path or '\\監造日周月報表\\' in file_path:
            if '/日報表/' in file_path or '\\日報表\\' in file_path:
                return '監造日報'
            elif '/週報表/' in file_path or '\\週報表\\' in file_path:
                return '監造週報'
            elif '/月報表/' in file_path or '\\月報表\\' in file_path:
                return '監造月報'
            else:
                return '監造日報'
        
        # 基於檔名判斷
        elif ('營造' in filename or 'construction' in filename_lower):
            if '日報' in filename or 'daily' in filename_lower:
                return '營造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '營造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '營造月報'
            else:
                return '營造日報'
        
        elif ('監造' in filename or 'supervision' in filename_lower):
            if '日報' in filename or 'daily' in filename_lower:
                return '監造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '監造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '監造月報'
            else:
                return '監造日報'
        
        # 預設為監造日報
        return '監造日報'

    def read_original_supervision_data(self, file_path: str, report_type: str) -> Dict[str, Any]:
        """讀取原始監造/營造報表資料"""
        try:
            # 使用現有的Enhanced Excel Parser讀取
            excel_data = self.excel_parser.parse_excel_complete_data(file_path)
            
            if not excel_data.get('success'):
                return excel_data
            
            # 添加監造/營造特有的資料處理
            processed_data = self.process_supervision_specific_data(excel_data, report_type)
            
            # 計算總記錄數
            total_records = 0
            for sheet in processed_data.get('sheets', []):
                # 根據報表類型計算有效記錄數
                if report_type in ['監造日報', '營造日報']:
                    # 日報通常每個工作表代表一天的記錄
                    total_records += 1
                elif report_type in ['監造週報', '營造週報']:
                    # 週報通常包含7天的記錄
                    total_records += 7
                elif report_type in ['監造月報', '營造月報']:
                    # 月報根據實際天數計算
                    total_records += len([cell for cell in sheet.get('cells', []) if cell.get('value')])
            
            processed_data['total_records'] = total_records
            processed_data['report_type'] = report_type
            
            print(f"  ✅ 讀取完成: {total_records} 個記錄")
            return processed_data
            
        except Exception as e:
            print(f"  ❌ 讀取失敗: {str(e)}")
            return {'success': False, 'error': str(e)}

    def process_supervision_specific_data(self, excel_data: Dict[str, Any], report_type: str) -> Dict[str, Any]:
        """處理監造/營造報表特有資料"""
        # 添加報表類型特有的處理邏輯
        processed_data = excel_data.copy()
        
        # 根據報表類型添加特殊標記
        for sheet in processed_data.get('sheets', []):
            sheet['report_type'] = report_type
            
            # 添加監造/營造特有的欄位識別
            if '監造' in report_type:
                sheet['supervision_fields'] = self.extract_supervision_fields(sheet)
            elif '營造' in report_type:
                sheet['construction_fields'] = self.extract_construction_fields(sheet)
        
        return processed_data

    def extract_supervision_fields(self, sheet: Dict[str, Any]) -> Dict[str, Any]:
        """提取監造報表特有欄位"""
        supervision_fields = {}
        
        for cell in sheet.get('cells', []):
            value = cell.get('value', '')
            if value:
                # 監造報表特有欄位
                if '監造人員' in value or '監造者' in value:
                    supervision_fields['supervisor'] = cell['address']
                elif '監造日期' in value:
                    supervision_fields['supervision_date'] = cell['address']
                elif '監造項目' in value:
                    supervision_fields['supervision_items'] = cell['address']
                elif '缺失事項' in value:
                    supervision_fields['deficiency_items'] = cell['address']
        
        return supervision_fields

    def extract_construction_fields(self, sheet: Dict[str, Any]) -> Dict[str, Any]:
        """提取營造報表特有欄位"""
        construction_fields = {}
        
        for cell in sheet.get('cells', []):
            value = cell.get('value', '')
            if value:
                # 營造報表特有欄位
                if '工地負責人' in value or '營造廠' in value:
                    construction_fields['contractor'] = cell['address']
                elif '施工項目' in value:
                    construction_fields['construction_items'] = cell['address']
                elif '施工進度' in value:
                    construction_fields['progress'] = cell['address']
                elif '材料使用' in value:
                    construction_fields['materials'] = cell['address']
        
        return construction_fields