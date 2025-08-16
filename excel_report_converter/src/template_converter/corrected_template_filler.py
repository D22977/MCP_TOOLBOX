#!/usr/bin/env python3
# 修正的範本填充器 - 基於變數映射模型

import sqlite3
import openpyxl
from datetime import datetime, date

class CorrectedTemplateFiller:
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        
    def fill_single_day_template(self, worksheet, target_date: date):
        # 1. 建立固定結構
        self._create_fixed_structure(worksheet)
        # 2. 填入日期變數
        self._fill_daily_variables(worksheet, target_date)
        # 3. 填入專案變數
        self._fill_project_variables(worksheet)
        # 4. 填入進度變數
        self._fill_progress_variables(worksheet, target_date)
        
    def _create_fixed_structure(self, worksheet):
        worksheet['A1'] = '公共工程監造報表'
        worksheet['A3'] = '本日天氣：'
        worksheet['A4'] = '工程名稱：'
        worksheet['F3'] = '填報日期：'
        worksheet['F4'] = '工程地點：'
        
    def _fill_daily_variables(self, worksheet, target_date: date):
        roc_year = target_date.year - 1911
        date_str = f"{roc_year}年{target_date.month}月{target_date.day}日"
        worksheet['H5'] = date_str
        
    def _fill_project_variables(self, worksheet):
        worksheet['B4'] = '海軍馬祖基地指揮部住辦大樓新建工程'
        worksheet['G4'] = '連江縣南竿鄉'
        
    def _fill_progress_variables(self, worksheet, target_date: date):
        progress_data = self._extract_progress_data(target_date)
        if progress_data:
            if 'weather' in progress_data:
                worksheet['B3'] = progress_data['weather']
            if 'progress_b7' in progress_data:
                worksheet['B7'] = progress_data['progress_b7']
            if 'progress_d7' in progress_data:
                worksheet['D7'] = progress_data['progress_d7']
    
    def _extract_progress_data(self, target_date: date):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            cursor.execute('''
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND cell_address IN ('B3', 'B7', 'D7')
            ''', (sheet_name,))
            results = cursor.fetchall()
            conn.close()
            data = {}
            for cell_addr, cell_value in results:
                if cell_addr == 'B3':
                    data['weather'] = cell_value
                elif cell_addr == 'B7':
                    data['progress_b7'] = cell_value
                elif cell_addr == 'D7':
                    data['progress_d7'] = cell_value
            return data
        except Exception as e:
            print(f"資料庫查詢失敗: {e}")
            return {}
    
    def _get_weekday_chinese(self, target_date: date) -> str:
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        return weekdays[target_date.weekday()]
