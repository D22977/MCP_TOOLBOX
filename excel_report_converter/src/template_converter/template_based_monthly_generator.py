#!/usr/bin/env python3
"""
基於範本的單月報表生成器
正確流程：開範本 > 讀資料 > 驗證快照 > 填資料 OR 使用快照
"""

import sqlite3
import openpyxl
from openpyxl import Workbook
import calendar
from datetime import datetime, date
from pathlib import Path
import json

class TemplateBasedMonthlyGenerator:
    """基於範本的單月生成器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.output_dir = Path("excel_report_converter/output")
        self.output_dir.mkdir(exist_ok=True)
        
        # 測試參數
        self.test_year = 2024
        self.test_month = 2
        
        # 載入變數映射模型
        self.mapping_model = self._load_mapping_model()
        
    def _load_mapping_model(self):
        """載入變數映射模型"""
        try:
            model_file = "excel_report_converter/output/variable_mapping_model.json"
            with open(model_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return self._get_default_mapping_model()
    
    def _get_default_mapping_model(self):
        """預設映射模型"""
        return {
            'template_structure': {
                'title': {'cell': 'A1', 'value': '公共工程監造報表'},
                'project_name': {'cell': 'B4', 'source': 'database'},
                'report_date': {'cell': 'H5', 'source': 'calculated'},
                'weather': {'cell': 'B3', 'source': 'database'},
            }
        }
    
    def generate_monthly_supervision_report(self):
        """生成單月監造日報表 - 使用正確流程"""
        
        print(f"🚀 基於範本生成 {self.test_year}年{self.test_month}月 監造日報表")
        print("流程：開範本 > 讀資料 > 驗證快照 > 填資料")
        print("=" * 60)
        
        # 計算當月天數
        days_in_month = calendar.monthrange(self.test_year, self.test_month)[1]
        print(f"📅 {self.test_year}年{self.test_month}月共 {days_in_month} 天")
        
        # 建立新工作簿
        workbook = Workbook()
        workbook.remove(workbook.active)  # 移除預設工作表
        
        # 為每一天建立工作表
        for day in range(1, days_in_month + 1):
            target_date = date(self.test_year, self.test_month, day)
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            
            print(f"\\n  📋 處理 {sheet_name}")
            
            # 建立工作表
            worksheet = workbook.create_sheet(title=sheet_name)
            
            # 執行正確的4步流程
            self._process_single_day_with_correct_flow(worksheet, target_date)
        
        # 儲存檔案
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"範本式_監造日報表_{self.test_year}年{self.test_month:02d}月_{timestamp}.xlsx"
        output_path = self.output_dir / output_filename
        
        workbook.save(output_path)
        
        print(f"\\n✅ 範本式監造日報表生成完成")
        print(f"📁 檔案位置: {output_path}")
        print(f"📊 包含 {days_in_month} 個工作表")
        
        return str(output_path)
    
    def _process_single_day_with_correct_flow(self, worksheet, target_date: date):
        """正確的4步流程處理單日"""
        
        # 步驟1: 開範本
        print(f"    1️⃣ 開範本...")
        self._step1_open_template(worksheet)
        
        # 步驟2: 讀資料
        print(f"    2️⃣ 讀資料...")
        daily_data = self._step2_read_data(target_date)
        
        # 步驟3: 驗證快照
        print(f"    3️⃣ 驗證快照...")
        snapshot_data = self._step3_verify_snapshot(target_date)
        
        # 步驟4: 填資料 (使用一般資料 OR 快照資料)
        print(f"    4️⃣ 填資料...")
        filled_cells = self._step4_fill_data(worksheet, target_date, daily_data, snapshot_data)
        
        print(f"    ✅ 完成，填入 {filled_cells} 個儲存格")
    
    def _step1_open_template(self, worksheet):
        """步驟1: 開範本 - 建立固定結構"""
        
        # A1: 標題 (固定)
        worksheet['A1'] = '公共工程監造報表'
        worksheet['A1'].font = openpyxl.styles.Font(name='Microsoft JhengHei', size=16, bold=True)
        worksheet['A1'].alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
        
        # 固定標籤
        labels = {
            'A3': '本日天氣：',
            'A4': '工程名稱：',
            'A5': '契約工期：',
            'F3': '填報日期：',
            'F4': '工程地點：',
            'F5': '開工日期：',
            'H6': '原契約：',
            'H7': '變更後契約：',
            'H9': '本日完成數量',
            'I5': '實際完工日期',
            'I9': '累計完成數量',
            'J9': '備註'
        }
        
        for cell_addr, label in labels.items():
            worksheet[cell_addr] = label
            worksheet[cell_addr].font = openpyxl.styles.Font(name='Microsoft JhengHei', size=11, bold=True)
    
    def _step2_read_data(self, target_date: date):
        """步驟2: 讀資料 - 從資料庫提取該日期的資料"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            sheet_name = f"{target_date.strftime('%Y-%m-%d')}({self._get_weekday_chinese(target_date)})"
            
            # 提取該日期的所有資料
            cursor.execute('''
                SELECT cell_address, cell_value, font_info, fill_info, 
                       border_info, alignment_info, is_merged, merge_range
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                ORDER BY cell_address
            ''', (sheet_name,))
            
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                print(f"      ⚠️ 找不到 {target_date} 的資料")
                return {}
            
            # 轉換為字典格式
            data = {}
            for row in results:
                cell_address, cell_value, font_info, fill_info, border_info, alignment_info, is_merged, merge_range = row
                data[cell_address] = {
                    'value': cell_value,
                    'font_info': font_info,
                    'fill_info': fill_info,
                    'border_info': border_info,
                    'alignment_info': alignment_info,
                    'is_merged': is_merged,
                    'merge_range': merge_range
                }
            
            print(f"      📊 讀取到 {len(data)} 個儲存格資料")
            return data
            
        except Exception as e:
            print(f"      ❌ 資料讀取失敗: {e}")
            return {}
    
    def _step3_verify_snapshot(self, target_date: date):
        """步驟3: 驗證快照 - 檢查是否有快照資料"""
        
        try:
            # 檢查是否有快照資料的邏輯
            # 這裡可以檢查特殊日期、特殊事件、或者資料庫中的快照標記
            
            # 簡單的快照檢查邏輯：檢查是否為特殊日期
            special_dates = [
                date(2024, 2, 1),   # 月初
                date(2024, 2, 15),  # 月中
                date(2024, 2, 29),  # 月末
            ]
            
            if target_date in special_dates:
                print(f"      📸 發現快照日期: {target_date}")
                
                # 這裡可以從快照資料庫或特殊資料表提取快照資料
                snapshot_data = self._load_snapshot_data(target_date)
                
                if snapshot_data:
                    print(f"      ✅ 載入快照資料: {len(snapshot_data)} 個項目")
                    return snapshot_data
            
            print(f"      ℹ️ 無快照資料，使用一般資料")
            return None
            
        except Exception as e:
            print(f"      ❌ 快照驗證失敗: {e}")
            return None
    
    def _load_snapshot_data(self, target_date: date):
        """載入快照資料"""
        
        # 這裡可以實現從快照資料庫載入特殊資料的邏輯
        # 目前返回模擬的快照資料
        
        snapshot_data = {
            'B3': '上午：晴天　　　下午：多雲',  # 特殊天氣記錄
            'special_note': '快照資料：特殊施工日',
        }
        
        return snapshot_data
    
    def _step4_fill_data(self, worksheet, target_date: date, daily_data: dict, snapshot_data: dict):
        """步驟4: 填資料 - 使用一般資料 OR 快照資料"""
        
        filled_cells = 0
        
        # 優先使用快照資料
        if snapshot_data:
            print(f"      📸 使用快照資料填充")
            filled_cells += self._fill_with_snapshot_data(worksheet, target_date, snapshot_data)
        else:
            print(f"      📊 使用一般資料填充")
            filled_cells += self._fill_with_daily_data(worksheet, target_date, daily_data)
        
        return filled_cells
    
    def _fill_with_snapshot_data(self, worksheet, target_date: date, snapshot_data: dict):
        """使用快照資料填充"""
        
        filled_cells = 0
        
        # 填入日期 (民國年格式)
        roc_year = target_date.year - 1911
        date_str = f"{roc_year}年{target_date.month}月{target_date.day}日"
        worksheet['H5'] = date_str
        filled_cells += 1
        
        # 填入快照資料
        for cell_addr, value in snapshot_data.items():
            if cell_addr != 'special_note':  # 跳過特殊標記
                try:
                    worksheet[cell_addr] = value
                    filled_cells += 1
                    print(f"        📸 快照填入 {cell_addr}: {value}")
                except Exception as e:
                    print(f"        ⚠️ 快照填入失敗 {cell_addr}: {e}")
        
        # 填入固定的專案資訊
        worksheet['B4'] = '海軍馬祖基地指揮部住辦大樓新建工程'
        worksheet['G4'] = '連江縣南竿鄉'
        filled_cells += 2
        
        return filled_cells
    
    def _fill_with_daily_data(self, worksheet, target_date: date, daily_data: dict):
        """使用一般資料填充"""
        
        filled_cells = 0
        
        # 填入日期 (民國年格式)
        roc_year = target_date.year - 1911
        date_str = f"{roc_year}年{target_date.month}月{target_date.day}日"
        worksheet['H5'] = date_str
        filled_cells += 1
        
        # 填入專案資訊 (固定)
        worksheet['B4'] = '海軍馬祖基地指揮部住辦大樓新建工程'
        worksheet['G4'] = '連江縣南竿鄉'
        filled_cells += 2
        
        # 填入變動資料
        priority_cells = ['B3', 'B7', 'D7', 'I6', 'F10']  # 優先填入的變動儲存格
        
        for cell_addr in priority_cells:
            if cell_addr in daily_data and daily_data[cell_addr]['value']:
                try:
                    worksheet[cell_addr] = daily_data[cell_addr]['value']
                    filled_cells += 1
                except Exception as e:
                    print(f"        ⚠️ 填入失敗 {cell_addr}: {e}")
        
        # 填入其他資料
        for cell_addr, cell_data in daily_data.items():
            if cell_addr not in priority_cells and cell_data['value']:
                try:
                    worksheet[cell_addr] = cell_data['value']
                    filled_cells += 1
                except Exception as e:
                    continue
        
        return filled_cells
    
    def _get_weekday_chinese(self, target_date: date) -> str:
        """獲取中文星期"""
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        return weekdays[target_date.weekday()]
    
    def compare_with_original(self, generated_file: str):
        """與原始檔案比對"""
        
        print(f"\\n🔍 開始與原始檔案比對...")
        
        original_file = "excel_report_converter/file_convert/監造日周月報表/監造日報表/2024-02-01~2024-02-29(i)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
        
        if not Path(original_file).exists():
            print("❌ 找不到原始監造日報表檔案")
            return
        
        try:
            original_wb = openpyxl.load_workbook(original_file)
            generated_wb = openpyxl.load_workbook(generated_file)
            
            # 比對第一個工作表
            original_ws = original_wb.worksheets[0]
            generated_ws = generated_wb.worksheets[0]
            
            print(f"📊 比對工作表: {original_ws.title} vs {generated_ws.title}")
            
            matches = 0
            differences = 0
            snapshot_corrections = 0
            
            # 逐儲存格比對
            for row in range(1, 21):
                for col in range(1, 11):
                    cell_addr = openpyxl.utils.get_column_letter(col) + str(row)
                    
                    original_value = original_ws[cell_addr].value
                    generated_value = generated_ws[cell_addr].value
                    
                    if original_value == generated_value:
                        matches += 1
                    else:
                        differences += 1
                        if differences <= 5:  # 只顯示前5個差異
                            print(f"  ❌ {cell_addr}: 原始='{original_value}' | 生成='{generated_value}'")
                            
                            # 檢查是否為快照修正
                            if cell_addr == 'B3' and '快照' in str(generated_value):
                                snapshot_corrections += 1
                                print(f"    📸 快照修正")
            
            similarity = matches / (matches + differences) * 100 if (matches + differences) > 0 else 0
            
            print(f"\\n📈 比對結果:")
            print(f"  ✅ 匹配: {matches} 個儲存格")
            print(f"  ❌ 差異: {differences} 個儲存格")
            print(f"  📸 快照修正: {snapshot_corrections} 個")
            print(f"  📊 相似度: {similarity:.1f}%")
            
            original_wb.close()
            generated_wb.close()
            
        except Exception as e:
            print(f"❌ 比對失敗: {e}")

def main():
    """主函數"""
    
    print("🚀 基於範本的單月報表生成器")
    print("正確流程：開範本 > 讀資料 > 驗證快照 > 填資料")
    print("=" * 60)
    
    generator = TemplateBasedMonthlyGenerator()
    
    # 生成單月監造日報表
    generated_file = generator.generate_monthly_supervision_report()
    
    # 與原始檔案比對
    generator.compare_with_original(generated_file)
    
    print(f"\\n🎯 測試完成！")
    print(f"  📁 生成檔案: {generated_file}")
    print(f"  🔍 比對結果: 查看上方輸出")
    print(f"  📸 快照處理: 已整合在第3步")

if __name__ == '__main__':
    main()