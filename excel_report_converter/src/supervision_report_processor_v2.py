#!/usr/bin/env python3
"""
監造報表處理器 V2
正確處理多工作表結構，以日期為主鍵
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

try:
    from MCP_Toolbox.core.unified_memory_startup import UnifiedMemoryStartup
    # 注意：template_detector 和 real_data_analyzer 可能也需要更新路徑
    MCP_AVAILABLE = True
    print("🔧 使用新的統一記憶系統")
except ImportError as e:
    print(f"⚠️ MCP_Toolbox 統一記憶系統導入失敗: {e}")
    MCP_AVAILABLE = False

sys.path.append('src')
from database.database_manager import DatabaseManager
from input_layer.enhanced_excel_parser import EnhancedExcelParser
from input_layer.supervision_report_parser import SupervisionReportParser


from src.analysis.template_analyzer import TemplateAnalyzer

class SupervisionReportProcessorV2:
    """監造報表處理器 V2 - 正確處理多工作表結構，支援監造和營造報表"""
    
    def __init__(self, db_path: str = r"excel_reports.db"):
        self.db_manager = DatabaseManager(db_path)
        self.excel_parser = EnhancedExcelParser()
        self.supervision_parser = SupervisionReportParser()
        self.template_analyzer = TemplateAnalyzer()
        self.template_analyzer.learn_from_directory("C:\\dev\\excel_report_converter\\file_convert")
        
        # 初始化 MCP_Toolbox 工具
        if MCP_AVAILABLE:
            try:
                memory_startup = UnifiedMemoryStartup()
                if memory_startup.initialize_memory_system():
                    self.memory_system = memory_startup.memory_system
                    self.mcp_available = True
                    print("🔗 統一記憶系統已連接")
                else:
                    self.mcp_available = False
                    print("⚠️ 統一記憶系統初始化失敗")
            except Exception as e:
                print(f"⚠️ 統一記憶系統連接失敗: {e}")
                self.mcp_available = False
        else:
            self.mcp_available = False
        
        print(f"🏗️ 監造報表處理器 V2 已初始化")
    
    def process_supervision_file(self, file_path: str) -> Dict[str, Any]:
        """處理單個監造報表檔案 - 正確處理多工作表結構"""
        try:
            file_path_obj = Path(file_path)
            
            # 基本檔案資訊
            file_info = {
                'filename': file_path_obj.name,
                'filepath': str(file_path_obj),
                'file_size': file_path_obj.stat().st_size,
                'file_hash': self._calculate_file_hash(file_path)
            }
            
            # 判斷報表類型（結合路徑和內容）
            supervision_type = self._determine_supervision_type(file_info['filename'], file_path)
            
            # 讀取 Excel 檔案
            workbook = pd.ExcelFile(file_path)
            sheet_names = workbook.sheet_names
            
            print(f"📊 檔案類型: {supervision_type}")
            print(f"📋 工作表數量: {len(sheet_names)}")
            print(f"📋 工作表名稱: {sheet_names}")
            
            saved_records = []
            
            # 判斷是否為日報表類型（監造日報或營造日報）
            if supervision_type in ['日報', '監造日報', '營造日報']:
                # 日報表：每個工作表代表一天
                for sheet_name in sheet_names:
                    # 從工作表名稱提取日期
                    report_date = self._extract_date_from_sheet_name(sheet_name)
                    
                    if not report_date:
                        print(f"⚠️ 跳過無法提取日期的工作表: {sheet_name}")
                        continue
                    
                    # 檢查是否已存在
                    if self._is_record_exists(file_info['filename'], report_date, supervision_type):
                        print(f"⚠️ 跳過重複記錄: {sheet_name} ({report_date})")
                        continue
                    
                    # 讀取工作表內容
                    sheet_data = self._read_sheet_content(file_path, sheet_name)
                    
                    # 根據報表類型選擇儲存方法
                    if supervision_type in ['營造日報', '營造週報', '營造月報']:
                        record_id = self._save_construction_record(
                            file_info, supervision_type, report_date, sheet_name, sheet_data
                        )
                    else:
                        record_id = self._save_supervision_record(
                            file_info, supervision_type, report_date, sheet_name, sheet_data
                        )
                    
                    if record_id:
                        saved_records.append({
                            'id': record_id,
                            'date': report_date,
                            'sheet': sheet_name
                        })
                        print(f"✅ 儲存日報: {sheet_name} ({report_date}) -> ID {record_id}")
            
            else:
                # 週報表/月報表：整個檔案代表一個報表
                report_date = self._extract_date_from_filename(file_info['filename'])
                
                if not report_date:
                    # 使用檔案修改時間
                    file_mtime = file_path_obj.stat().st_mtime
                    report_date = datetime.fromtimestamp(file_mtime).strftime('%Y-%m-%d')
                
                # 檢查是否已存在
                if self._is_record_exists(file_info['filename'], report_date, supervision_type):
                    print(f"⚠️ 跳過重複記錄: {file_info['filename']} ({report_date})")
                else:
                    # 讀取主要工作表內容
                    main_sheet = self._find_main_sheet(sheet_names, supervision_type)
                    sheet_data = self._read_sheet_content(file_path, main_sheet)
                    
                    # 根據報表類型選擇儲存方法
                    if supervision_type in ['營造日報', '營造週報', '營造月報']:
                        record_id = self._save_construction_record(
                            file_info, supervision_type, report_date, main_sheet, sheet_data
                        )
                    else:
                        record_id = self._save_supervision_record(
                            file_info, supervision_type, report_date, main_sheet, sheet_data
                        )
                    
                    if record_id:
                        saved_records.append({
                            'id': record_id,
                            'date': report_date,
                            'sheet': main_sheet
                        })
                        print(f"✅ 儲存{supervision_type}: {file_info['filename']} ({report_date}) -> ID {record_id}")
            
            # 檢查資料完整性（針對日報）
            completeness_check = None
            if supervision_type in ['日報', '監造日報', '營造日報']:
                completeness_check = self._check_monthly_completeness(saved_records, supervision_type)
            
            return {
                'success': True,
                'file_info': file_info,
                'supervision_type': supervision_type,
                'saved_records': saved_records,
                'total_saved': len(saved_records),
                'completeness_check': completeness_check
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f"處理檔案失敗: {str(e)}"
            }
    
    def _determine_supervision_type(self, filename: str, file_path: str = None) -> str:
        """判斷監造/營造報表類型 - 結合路徑和內容判別"""
        filename_lower = filename.lower()
        
        # 第一階段：路徑快速判別
        path_type = self._determine_type_by_path(filename)
        
        # 第二階段：內容深度判別（如果有檔案路徑）
        if file_path and os.path.exists(file_path):
            content_type = self._determine_type_by_content(file_path)
            if content_type != '未知':
                print(f"🔍 內容判別: {content_type} (路徑判別: {path_type})")
                return content_type
        
        return path_type
    
    def _determine_type_by_path(self, filename: str) -> str:
        """基於路徑的類型判別（原有邏輯）"""
        filename_lower = filename.lower()
        
        # 路徑優先判斷（更準確）
        if '/營造日周月報表/' in filename or '\\營造日周月報表\\' in filename:
            if '/日報表/' in filename or '\\日報表\\' in filename:
                return '營造日報'
            elif '/週報表/' in filename or '\\週報表\\' in filename:
                return '營造週報'
            elif '/月報表/' in filename or '\\月報表\\' in filename:
                return '營造月報'
            else:
                return '營造日報'
        
        elif '/監造日周月報表/' in filename or '\\監造日周月報表\\' in filename:
            if '/日報表/' in filename or '\\日報表\\' in filename:
                return '監造日報'
            elif '/週報表/' in filename or '\\週報表\\' in filename:
                return '監造週報'
            elif '/月報表/' in filename or '\\月報表\\' in filename:
                return '監造月報'
            else:
                return '監造日報'
        
        # 營造報表判斷 (明確包含營造關鍵字)
        elif ('營造' in filename or 'construction' in filename_lower):
            if '日報' in filename or 'daily' in filename_lower or '_write' in filename_lower:
                return '營造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '營造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '營造月報'
            else:
                return '營造日報'  # 預設為日報
        
        # 監造報表判斷 (包含 _write 但在監造目錄下的檔案)
        elif ('監造' in filename or 'supervision' in filename_lower or 
              ('_write' in filename_lower and '/監造' in filename)):
            if '日報' in filename or 'daily' in filename_lower or '_write' in filename_lower:
                return '監造日報'
            elif '週報' in filename or 'weekly' in filename_lower:
                return '監造週報'
            elif '月報' in filename or 'monthly' in filename_lower:
                return '監造月報'
            else:
                return '監造日報'  # 預設為日報
        
        # 路徑判斷
        elif '/營造日周月報表/' in filename or '\\營造日周月報表\\' in filename:
            if '/日報表/' in filename or '\\日報表\\' in filename:
                return '營造日報'
            elif '/週報表/' in filename or '\\週報表\\' in filename:
                return '營造週報'
            elif '/月報表/' in filename or '\\月報表\\' in filename:
                return '營造月報'
            else:
                return '營造日報'
        
        elif '/監造日周月報表/' in filename or '\\監造日周月報表\\' in filename:
            if '/日報表/' in filename or '\\日報表\\' in filename:
                return '監造日報'
            elif '/週報表/' in filename or '\\週報表\\' in filename:
                return '監造週報'
            elif '/月報表/' in filename or '\\月報表\\' in filename:
                return '監造月報'
            else:
                return '監造日報'
        
        # 通用判斷
        elif ('日報' in filename or 'daily' in filename_lower):
            return '日報'  # 通用日報
        elif ('週報' in filename or 'weekly' in filename_lower):
            return '週報'  # 通用週報
        elif ('月報' in filename or 'monthly' in filename_lower):
            return '月報'  # 通用月報
        else:
            return '未知'
    
    def _determine_type_by_content(self, file_path: str) -> str:
        """基於真實範本的內容識別"""
        try:
            # 讀取第一個工作表進行範本分析
            workbook = pd.ExcelFile(file_path)
            first_sheet = workbook.sheet_names[0]
            df = pd.read_excel(file_path, sheet_name=first_sheet, nrows=15)  # 讀前15行
            
            # 將DataFrame轉換為字符串進行分析
            content_text = df.to_string()
            
            # 基於真實範本的識別邏輯
            return self._identify_by_real_template(df, content_text)
            
        except Exception as e:
            print(f"⚠️ 內容判別失敗: {str(e)}")
            return '未知'
    
    def _identify_by_real_template(self, df: pd.DataFrame, content_text: str) -> str:
        """基於真實範本特徵的識別"""
        
        # 關鍵識別特徵（基於真實分析）
        supervision_identifiers = [
            '公共工程監造報表',  # 最強識別特徵
            '監造報表',
            '監造工程師',
            '品質管制',
            '施工查核'
        ]
        
        construction_identifiers = [
            '建築物施工日誌',    # 最強識別特徵
            '施工日誌',
            '承攬廠商名稱',
            '依施工計畫書執行',
            '營造廠',
            '累計工期',
            '剩餘工期'
        ]
        
        # 計算匹配分數
        supervision_score = 0
        construction_score = 0
        
        for identifier in supervision_identifiers:
            if identifier in content_text:
                if identifier == '公共工程監造報表':
                    supervision_score += 10  # 最高權重
                else:
                    supervision_score += 1
        
        for identifier in construction_identifiers:
            if identifier in content_text:
                if identifier == '建築物施工日誌':
                    construction_score += 10  # 最高權重
                elif identifier in ['承攬廠商名稱', '依施工計畫書執行']:
                    construction_score += 3   # 高權重
                else:
                    construction_score += 1
        
        # 結構特徵輔助判斷
        row_count = len(df)
        
        # 監造日報通常34行左右，營造日報55行左右
        if 30 <= row_count <= 40:
            supervision_score += 2
        elif 50 <= row_count <= 60:
            construction_score += 2
        
        # 判斷結果
        if supervision_score > construction_score:
            # 進一步判斷是日報、週報還是月報
            if '本日天氣' in content_text or '填報日期' in content_text:
                return '監造日報'
            elif '本週' in content_text or '週報' in content_text:
                return '監造週報'
            elif '本月' in content_text or '月報' in content_text:
                return '監造月報'
            else:
                return '監造日報'  # 預設
                
        elif construction_score > supervision_score:
            # 進一步判斷是日報、週報還是月報
            if '本日天氣' in content_text or '填報日期' in content_text:
                return '營造日報'
            elif '本週' in content_text or '週報' in content_text:
                return '營造週報'
            elif '本月' in content_text or '月報' in content_text:
                return '營造月報'
            else:
                return '營造日報'  # 預設
        else:
            return '未知'
    

    
    def _check_monthly_completeness(self, saved_records: List[Dict], report_type: str) -> Dict[str, Any]:
        """檢查月份資料完整性"""
        if not saved_records:
            return {'status': 'empty', 'message': '沒有記錄'}
        
        # 提取所有日期
        dates = []
        for record in saved_records:
            try:
                record_date = datetime.strptime(record['date'], '%Y-%m-%d').date()
                dates.append(record_date)
            except:
                continue
        
        if not dates:
            return {'status': 'invalid', 'message': '無有效日期'}
        
        # 按月份分組檢查
        monthly_check = {}
        for record_date in dates:
            year_month = f"{record_date.year}-{record_date.month:02d}"
            
            if year_month not in monthly_check:
                # 計算該月應有的工作日數
                year, month = record_date.year, record_date.month
                days_in_month = calendar.monthrange(year, month)[1]
                
                # 計算工作日（排除週末，簡化處理）
                workdays = []
                for day in range(1, days_in_month + 1):
                    check_date = date(year, month, day)
                    if check_date.weekday() < 5:  # 週一到週五
                        workdays.append(check_date)
                
                monthly_check[year_month] = {
                    'expected_workdays': len(workdays),
                    'actual_records': 0,
                    'missing_dates': [],
                    'workdays': workdays
                }
            
            monthly_check[year_month]['actual_records'] += 1
        
        # 檢查缺失日期
        for year_month, check_info in monthly_check.items():
            recorded_dates = [d for d in dates if f"{d.year}-{d.month:02d}" == year_month]
            for workday in check_info['workdays']:
                if workday not in recorded_dates:
                    check_info['missing_dates'].append(workday.strftime('%Y-%m-%d'))
        
        # 生成完整性報告
        completeness_report = {
            'status': 'checked',
            'total_months': len(monthly_check),
            'monthly_details': monthly_check,
            'summary': []
        }
        
        for year_month, info in monthly_check.items():
            completeness_rate = (info['actual_records'] / info['expected_workdays']) * 100
            summary = {
                'month': year_month,
                'completeness_rate': round(completeness_rate, 1),
                'actual_records': info['actual_records'],
                'expected_workdays': info['expected_workdays'],
                'missing_count': len(info['missing_dates']),
                'status': '完整' if completeness_rate >= 90 else '不完整'
            }
            completeness_report['summary'].append(summary)
        
        return completeness_report
    
    def _extract_date_from_sheet_name(self, sheet_name: str) -> Optional[str]:
        """從工作表名稱提取日期 (如: 2024-01-01(星期一))"""
        # 匹配格式: 2024-01-01(星期一)
        date_pattern = r'(\d{4})-(\d{1,2})-(\d{1,2})'
        match = re.search(date_pattern, sheet_name)
        
        if match:
            year, month, day = match.groups()
            return f"{year}-{int(month):02d}-{int(day):02d}"
        
        return None
    
    def _extract_date_from_filename(self, filename: str) -> Optional[str]:
        """從檔案名稱提取日期 (如: 2024-01-01~2024-01-31)"""
        # 匹配格式: 2024-01-01~2024-01-31 (取開始日期)
        date_pattern = r'(\d{4})-(\d{1,2})-(\d{1,2})~'
        match = re.search(date_pattern, filename)
        
        if match:
            year, month, day = match.groups()
            return f"{year}-{int(month):02d}-{int(day):02d}"
        
        # 匹配單一日期格式
        date_pattern = r'(\d{4})-(\d{1,2})-(\d{1,2})'
        match = re.search(date_pattern, filename)
        
        if match:
            year, month, day = match.groups()
            return f"{year}-{int(month):02d}-{int(day):02d}"
        
        return None
    
    def _is_record_exists(self, filename: str, report_date: str, supervision_type: str) -> bool:
        """檢查記錄是否已存在"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 根據報表類型選擇不同的表格檢查
            if supervision_type in ['營造日報', '營造週報', '營造月報']:
                # 檢查 report_data 表
                cursor.execute('''
                    SELECT id FROM report_data 
                    WHERE source_file_name = ? AND fill_date = ? AND report_type = ?
                ''', (filename, report_date, supervision_type))
            else:
                # 檢查 supervision_reports 表
                cursor.execute('''
                    SELECT id FROM supervision_reports 
                    WHERE filename = ? AND report_date = ? AND supervision_type = ?
                ''', (filename, report_date, supervision_type))
            
            result = cursor.fetchone()
            conn.close()
            
            return result is not None
            
        except Exception as e:
            print(f"⚠️ 檢查記錄存在性失敗: {str(e)}")
            return False
    
    def _read_sheet_content(self, file_path: str, sheet_name: str) -> Dict[str, Any]:
        """讀取工作表內容"""
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # 提取關鍵資訊
            sheet_data = {
                'sheet_name': sheet_name,
                'dimensions': {
                    'rows': len(df),
                    'columns': len(df.columns)
                },
                'sample_data': df.head(5).to_dict() if not df.empty else {},
                'has_data': not df.empty
            }
            
            return sheet_data
            
        except Exception as e:
            print(f"⚠️ 讀取工作表失敗 {sheet_name}: {str(e)}")
            return {'sheet_name': sheet_name, 'error': str(e)}
    
    def _find_main_sheet(self, sheet_names: List[str], supervision_type: str) -> str:
        """找到主要的工作表"""
        # 週報表/月報表的主要工作表
        for sheet_name in sheet_names:
            if supervision_type in sheet_name or '報表' in sheet_name:
                return sheet_name
        
        # 如果找不到，返回第一個非封面的工作表
        for sheet_name in sheet_names:
            if '封面' not in sheet_name:
                return sheet_name
        
        # 最後返回第一個工作表
        return sheet_names[0] if sheet_names else ''
    
    def _save_supervision_record(self, file_info: Dict[str, Any], supervision_type: str, 
                                report_date: str, sheet_name: str, sheet_data: Dict[str, Any]) -> Optional[int]:
        """儲存單一監造報表記錄，並在異常時創建快照"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 檢查監造報表是否需要創建快照
            should_create_snapshot = self._should_create_supervision_snapshot(sheet_data, supervision_type)
            
            cursor.execute('''
                INSERT INTO supervision_reports (
                    filename, file_path, report_date, file_size, sheet_count, total_cells,
                    structure_hash, supervision_type, project_phase, supervisor_name,
                    construction_progress, quality_rating, raw_data, cell_data, analysis_result
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                file_info.get('filename', ''),
                file_info.get('filepath', ''),
                report_date,
                file_info.get('file_size', 0),
                1,  # 單一工作表
                sheet_data.get('dimensions', {}).get('rows', 0) * sheet_data.get('dimensions', {}).get('columns', 0),
                file_info.get('file_hash', ''),
                supervision_type,
                None,  # project_phase
                None,  # supervisor_name
                None,  # construction_progress
                None,  # quality_rating
                json.dumps(sheet_data, ensure_ascii=False),
                json.dumps(sheet_data.get('sample_data', {}), ensure_ascii=False),
                json.dumps({
                    'sheet_name': sheet_name,
                    'report_date': report_date,
                    'supervision_type': supervision_type
                }, ensure_ascii=False)
            ))
            
            record_id = cursor.lastrowid
            
            # 如果需要，創建監造報表快照記錄
            if should_create_snapshot:
                snapshot_id = self._create_supervision_snapshot_record(
                    cursor, file_info, supervision_type, sheet_name, sheet_data
                )
                print(f"📸 已創建監造報表快照記錄: ID={snapshot_id}")
            
            conn.commit()
            conn.close()
            
            return record_id
            
        except Exception as e:
            print(f"❌ 儲存記錄失敗: {str(e)}")
            return None
    
    def _save_construction_record(self, file_info: Dict[str, Any], construction_type: str, 
                                report_date: str, sheet_name: str, sheet_data: Dict[str, Any]) -> Optional[int]:
        """儲存單一營造報表記錄到 report_data 表，並在異常時創建快照"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # 準備資料
            raw_data_json = json.dumps(sheet_data, ensure_ascii=False, default=str)
            cell_data_json = json.dumps(sheet_data.get('sample_data', {}), ensure_ascii=False, default=str)
            
            # 檢查是否需要創建快照（營造報表異常處理）
            should_create_snapshot = self._should_create_snapshot(sheet_data, construction_type)
            
            # 插入記錄到 report_data 表
            cursor.execute("""
                INSERT INTO report_data (
                    source_file_name, original_file_name, report_type, sheet_name, sheet_index,
                    fill_date, file_hash, raw_data, cell_data, imported_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                file_info.get('filename', ''),
                file_info.get('filename', ''),
                construction_type,
                sheet_name,
                0,  # sheet_index 預設為 0
                report_date,
                file_info.get('file_hash', ''),
                raw_data_json,
                cell_data_json,
                datetime.now().isoformat()
            ))
            
            record_id = cursor.lastrowid
            
            # 如果需要，創建快照記錄
            if should_create_snapshot:
                snapshot_id = self._create_snapshot_record(
                    cursor, file_info, construction_type, sheet_name, sheet_data
                )
                print(f"📸 已創建快照記錄: ID={snapshot_id}")
            
            conn.commit()
            conn.close()
            
            return record_id
            
        except Exception as e:
            print(f"❌ 儲存營造報表記錄失敗: {str(e)}")
            return None
    
    def _should_create_snapshot(self, sheet_data: Dict[str, Any], construction_type: str) -> bool:
        """判斷營造報表是否需要創建快照 - 基於與標準範本的差異"""
        # 獲取標準範本
        template_spec = self.template_analyzer.get_template_specification(construction_type)
        if template_spec['template_type'] == '未知':
            return True # 如果沒有範本可比對，視為異常

        # 比較結構
        current_structure = {
            'total_rows': sheet_data.get('dimensions', {}).get('rows', 0),
            'total_cols': sheet_data.get('dimensions', {}).get('columns', 0)
        }

        template_structure = template_spec['structure']

        # 比較行數和列數，允許一定的容錯範圍
        if not (template_structure['total_rows'] * 0.9 <= current_structure['total_rows'] <= template_structure['total_rows'] * 1.1):
            return True

        if not (template_structure['total_cols'] * 0.9 <= current_structure['total_cols'] <= template_structure['total_cols'] * 1.1):
            return True

        # 未來可以加入更複雜的結構簽名比較

        return False
    
    def _should_create_supervision_snapshot(self, sheet_data: Dict[str, Any], supervision_type: str) -> bool:
        """判斷監造報表是否需要創建快照 - 基於與標準範本的差異"""
        # 獲取標準範本
        template_spec = self.template_analyzer.get_template_specification(supervision_type)
        if template_spec['template_type'] == '未知':
            return True # 如果沒有範本可比對，視為異常

        # 比較結構
        current_structure = {
            'total_rows': sheet_data.get('dimensions', {}).get('rows', 0),
            'total_cols': sheet_data.get('dimensions', {}).get('columns', 0)
        }

        template_structure = template_spec['structure']

        # 比較行數和列數，允許一定的容錯範圍
        if not (template_structure['total_rows'] * 0.9 <= current_structure['total_rows'] <= template_structure['total_rows'] * 1.1):
            return True

        if not (template_structure['total_cols'] * 0.9 <= current_structure['total_cols'] <= template_structure['total_cols'] * 1.1):
            return True

        # 未來可以加入更複雜的結構簽名比較

        return False
    
    def _calculate_data_density(self, sheet_data: Dict[str, Any]) -> float:
        """計算工作表的資料密度"""
        dimensions = sheet_data.get('dimensions', {})
        rows = dimensions.get('rows', 0)
        cols = dimensions.get('columns', 0)
        
        if rows == 0 or cols == 0:
            return 0.0
        
        total_cells = rows * cols
        sample_data = sheet_data.get('sample_data', {})
        
        # 計算非空儲存格數量
        non_empty_cells = 0
        for col_data in sample_data.values():
            if isinstance(col_data, dict):
                for value in col_data.values():
                    if value is not None and str(value).strip():
                        non_empty_cells += 1
        
        return (non_empty_cells / total_cells) * 100 if total_cells > 0 else 0.0
    
    def _create_snapshot_record(self, cursor, file_info: Dict[str, Any], 
                               construction_type: str, sheet_name: str, 
                               sheet_data: Dict[str, Any]) -> Optional[int]:
        """創建快照記錄（整合舊系統的快照功能）"""
        try:
            dimensions = sheet_data.get('dimensions', {})
            
            # 準備快照資料（基於舊系統的邏輯）
            column_mapping = json.dumps({
                'detected_columns': list(sheet_data.get('sample_data', {}).keys())[:10],
                'mapping_confidence': 0.85,
                'structure_type': 'complex_construction_report'
            })
            
            sheet_structure = json.dumps({
                'total_rows': dimensions.get('rows', 0),
                'total_cols': dimensions.get('columns', 0),
                'data_start_row': 3,
                'header_row': 1,
                'has_merged_cells': True
            })
            
            style_info = json.dumps({
                'has_formatting': True,
                'complexity_score': 0.8,
                'requires_special_handling': True,
                'snapshot_reason': 'construction_report_complexity'
            })
            
            # 插入快照記錄
            cursor.execute("""
                INSERT INTO snapshot_log (
                    file_name, sheet_name, report_type, column_mapping,
                    style_info, sheet_structure, file_hash,
                    total_rows, total_cols, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                file_info.get('filename', ''),
                sheet_name,
                construction_type,
                column_mapping,
                style_info,
                sheet_structure,
                file_info.get('file_hash', ''),
                dimensions.get('rows', 0),
                dimensions.get('columns', 0),
                datetime.now().isoformat()
            ))
            
            return cursor.lastrowid
            
        except Exception as e:
            print(f"⚠️ 創建快照記錄失敗: {str(e)}")
            return None
    
    def _create_supervision_snapshot_record(self, cursor, file_info: Dict[str, Any], 
                                          supervision_type: str, sheet_name: str, 
                                          sheet_data: Dict[str, Any]) -> Optional[int]:
        """創建監造報表快照記錄"""
        try:
            dimensions = sheet_data.get('dimensions', {})
            
            # 準備監造報表快照資料
            column_mapping = json.dumps({
                'detected_columns': list(sheet_data.get('sample_data', {}).keys())[:10],
                'mapping_confidence': 0.9,  # 監造報表通常結構較標準
                'structure_type': 'supervision_report_anomaly'
            })
            
            sheet_structure = json.dumps({
                'total_rows': dimensions.get('rows', 0),
                'total_cols': dimensions.get('columns', 0),
                'data_start_row': 2,  # 監造報表通常從第2行開始
                'header_row': 1,
                'has_merged_cells': False  # 監造報表通常較簡潔
            })
            
            style_info = json.dumps({
                'has_formatting': True,
                'complexity_score': 0.6,  # 監造報表複雜度通常較低
                'requires_special_handling': True,
                'snapshot_reason': 'supervision_report_anomaly',
                'anomaly_type': self._detect_supervision_anomaly_type(sheet_data, supervision_type)
            })
            
            # 插入監造報表快照記錄
            cursor.execute("""
                INSERT INTO snapshot_log (
                    file_name, sheet_name, report_type, column_mapping,
                    style_info, sheet_structure, file_hash,
                    total_rows, total_cols, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                file_info.get('filename', ''),
                sheet_name,
                supervision_type,
                column_mapping,
                style_info,
                sheet_structure,
                file_info.get('file_hash', ''),
                dimensions.get('rows', 0),
                dimensions.get('columns', 0),
                datetime.now().isoformat()
            ))
            
            return cursor.lastrowid
            
        except Exception as e:
            print(f"⚠️ 創建監造報表快照記錄失敗: {str(e)}")
            return None
    
    def _detect_supervision_anomaly_type(self, sheet_data: Dict[str, Any], supervision_type: str) -> str:
        """檢測監造報表異常類型"""
        dimensions = sheet_data.get('dimensions', {})
        rows = dimensions.get('rows', 0)
        cols = dimensions.get('columns', 0)
        has_data = sheet_data.get('has_data', False)
        
        if not has_data:
            return 'empty_structure'
        elif rows < 5 and cols < 5:
            return 'too_simple'
        elif supervision_type in ['監造日報', '日報'] and (rows > 40 or cols > 8):
            return 'oversized_daily'
        elif supervision_type in ['監造週報', '週報'] and (rows > 35 or cols > 8):
            return 'oversized_weekly'
        elif supervision_type in ['監造月報', '月報'] and (rows > 50 or cols > 10):
            return 'oversized_monthly'
        else:
            return 'unknown_anomaly'
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """計算檔案雜湊值"""
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            return file_hash
        except Exception:
            return ""
    
    def process_supervision_directory(self, directory_path: str) -> Dict[str, Any]:
        """處理監造報表目錄"""
        print(f"📁 開始處理監造報表目錄: {directory_path}")
        
        directory = Path(directory_path)
        if not directory.exists():
            return {"error": f"目錄不存在: {directory_path}"}
        
        # 搜尋所有 Excel 檔案
        excel_files = []
        for pattern in ['*.xlsx', '*.xls']:
            excel_files.extend(directory.glob(f"**/{pattern}"))
        
        if not excel_files:
            return {"error": "未找到 Excel 檔案"}
        
        print(f"📊 發現 {len(excel_files)} 個監造報表檔案")
        
        results = {
            "total_files": len(excel_files),
            "processed_files": 0,
            "failed_files": 0,
            "total_records": 0,
            "supervision_reports": [],
            "errors": []
        }
        
        for i, file_path in enumerate(excel_files, 1):
            print(f"📄 [{i}/{len(excel_files)}] 處理: {file_path.name}")
            
            try:
                result = self.process_supervision_file(str(file_path))
                
                if result.get('success'):
                    results["processed_files"] += 1
                    results["total_records"] += result.get('total_saved', 0)
                    results["supervision_reports"].append(result)
                else:
                    results["failed_files"] += 1
                    results["errors"].append({
                        "file": file_path.name,
                        "error": result.get('error', '未知錯誤')
                    })
                    
            except Exception as e:
                print(f"❌ 處理檔案失敗 {file_path.name}: {str(e)}")
                results["failed_files"] += 1
                results["errors"].append({
                    "file": file_path.name,
                    "error": str(e)
                })
        
        print(f"\n✅ 監造報表處理完成:")
        print(f"   檔案: {results['processed_files']}/{results['total_files']}")
        print(f"   記錄: {results['total_records']} 個")
        
        return results


def main():
    """主函數"""
    print("🏗️ 監造/營造報表處理器 V2 測試")
    print("=" * 50)
    
    processor = SupervisionReportProcessorV2()
    
    # 處理報表目錄
    if len(sys.argv) > 1:
        report_dir = sys.argv[1]
    else:
        # 預設處理監造報表，也可以處理營造報表
        report_dir = "file_convert/監造日周月報表"
        print("💡 提示：也可以處理營造報表目錄 file_convert/營造日周月報表")
    
    print(f"📁 處理目錄: {report_dir}")
    
    # 執行處理
    results = processor.process_supervision_directory(report_dir)
    
    if results.get('total_files', 0) > 0:
        print(f"\n📊 處理結果:")
        print(f"   總檔案: {results['total_files']}")
        print(f"   成功: {results['processed_files']}")
        print(f"   失敗: {results['failed_files']}")
        print(f"   總記錄: {results['total_records']}")
    else:
        print("❌ 沒有找到檔案進行處理")


if __name__ == '__main__':
    main()