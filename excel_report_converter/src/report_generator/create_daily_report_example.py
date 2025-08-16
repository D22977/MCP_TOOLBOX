#!/usr/bin/env python3
"""
使用資料庫範本創建具體日報表示例
展示從空白範本到完整日報表的過程
"""

import openpyxl
import sqlite3
from datetime import date
from pathlib import Path

class DailyReportCreator:
    """日報表創建器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        # 改用正確的監造最佳單一範本，而不是錯誤的資料庫範本
        self.template_path = "excel_report_converter/output/templates/監造最佳單一範本.xlsx"
        self.failed_db_template = "excel_report_converter/output/templates/supervision_blank_template_from_db.xlsx"
        
    def create_daily_report_example(self, target_date: str = "2024-02-04"):
        """創建具體日報表示例"""
        
        print(f"📋 使用正確的監造最佳範本創建 {target_date} 日報表")
        print("⚠️ 資料庫範本準確率只有27.2%，改用用戶正確範本")
        print("=" * 60)
        
        # 1. 載入正確的監造最佳範本
        print("📄 載入正確的監造最佳範本...")
        wb = openpyxl.load_workbook(self.template_path)
        ws = wb.active
        
        print(f"  ✅ 正確範本載入成功: {Path(self.template_path).name}")
        print(f"  ❌ 已棄用錯誤的資料庫範本: {Path(self.failed_db_template).name}")
        
        # 2. 從資料庫提取該日期的資料
        print(f"🔍 從資料庫提取 {target_date} 的資料...")
        data = self._extract_date_data(target_date)
        
        # 3. 填入資料到範本
        print("📝 填入資料到範本...")
        filled_count = self._fill_template_data(ws, data)
        
        # 4. 儲存完整日報表
        output_file = f"excel_report_converter/output/generated/daily_report_example_{target_date}.xlsx"
        wb.save(output_file)
        wb.close()
        
        print(f"\n✅ 日報表創建完成！")
        print(f"📄 檔案位置: {output_file}")
        print(f"📊 填入資料: {filled_count} 個儲存格")
        
        # 5. 驗證結果
        self._validate_created_report(output_file, target_date)
        
        return output_file
    
    def _extract_date_data(self, target_date: str):
        """從資料庫提取指定日期的資料"""
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 構建工作表名稱
            date_obj = date.fromisoformat(target_date)
            weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
            weekday = weekdays[date_obj.weekday()]
            sheet_name = f"{target_date}({weekday})"
            
            print(f"  🔍 查詢工作表: {sheet_name}")
            
            # 查詢該日期的所有資料
            cursor.execute("""
                SELECT cell_address, cell_value
                FROM complete_cell_data 
                WHERE file_name LIKE '%(i)%' 
                AND sheet_name = ?
                AND cell_value IS NOT NULL
                AND cell_value != ''
                ORDER BY cell_address
            """, (sheet_name,))
            
            results = cursor.fetchall()
            conn.close()
            
            data = {}
            for cell_address, cell_value in results:
                data[cell_address] = cell_value
            
            print(f"  📊 提取資料: {len(data)} 個儲存格")
            
            # 顯示關鍵資料
            key_cells = ['A1', 'A2', 'A3', 'A4', 'B3', 'B4', 'G3', 'H5']
            print(f"  🔑 關鍵資料:")
            for cell in key_cells:
                if cell in data:
                    value = data[cell][:30] + "..." if len(str(data[cell])) > 30 else data[cell]
                    print(f"    {cell}: {value}")
            
            return data
            
        except Exception as e:
            print(f"❌ 資料提取失敗: {e}")
            return {}
    
    def _fill_template_data(self, worksheet, data):
        """填入資料到範本 - 加入正確的格式處理"""
        
        filled_count = 0
        format_corrections = 0
        
        for cell_address, cell_value in data.items():
            try:
                # 格式修正處理
                corrected_value = self._apply_format_corrections(cell_address, cell_value)
                
                # 變動格處理 - 某些欄位應該保持空白
                if self._should_be_variable_cell(cell_address):
                    print(f"  🔄 跳過變動格 {cell_address}: 應保持空白供填入")
                    continue
                
                worksheet[cell_address] = corrected_value
                filled_count += 1
                
                if corrected_value != cell_value:
                    format_corrections += 1
                    print(f"  🎨 格式修正 {cell_address}: {cell_value} → {corrected_value}")
                    
            except Exception as e:
                print(f"  ⚠️ 填入失敗 {cell_address}: {e}")
        
        print(f"  ✅ 成功填入: {filled_count} 個儲存格")
        print(f"  🎨 格式修正: {format_corrections} 個")
        
        return filled_count
    
    def _apply_format_corrections(self, cell_address, cell_value):
        """應用格式修正"""
        
        # 百分比格式修正 (B7, D7)
        if cell_address in ['B7', 'D7']:
            try:
                if isinstance(cell_value, (int, float)):
                    percentage = float(cell_value) * 100
                    return f"{percentage:.2f}%"
                elif isinstance(cell_value, str) and cell_value.replace('.', '').isdigit():
                    percentage = float(cell_value) * 100
                    return f"{percentage:.2f}%"
            except:
                pass
        
        # 貨幣格式修正 (I6)
        if cell_address == 'I6':
            try:
                if isinstance(cell_value, (int, float)):
                    return f"{int(cell_value):,} 元"
                elif isinstance(cell_value, str) and cell_value.isdigit():
                    return f"{int(cell_value):,} 元"
            except:
                pass
        
        return cell_value
    
    def _should_be_variable_cell(self, cell_address):
        """判斷是否應該是變動格 (保持空白)"""
        
        # 這些欄位應該是變動內容，不應該有固定值
        variable_cells = [
            'A10',  # 施工進度
            'A11',  # 施工進度續
            'A12',  # 施工進度續
            'B10',  # 施工進度詳細
            'B11',  # 施工進度詳細續
            'B12'   # 施工進度詳細續
        ]
        
        return cell_address in variable_cells
    
    def _validate_created_report(self, output_file, target_date):
        """驗證創建的報表 - 包含格式條件和實體檔案比較"""
        
        print(f"\n🔍 驗證創建的報表...")
        
        try:
            # 1. 基本格式驗證
            basic_validation = self._basic_format_validation(output_file)
            
            # 2. 與實體檔案比較驗證
            real_file_validation = self._compare_with_real_file(output_file, target_date)
            
            # 3. 格式條件驗證
            format_validation = self._format_condition_validation(output_file)
            
            # 4. 綜合評估
            self._comprehensive_evaluation(basic_validation, real_file_validation, format_validation)
                
        except Exception as e:
            print(f"❌ 驗證失敗: {e}")
    
    def _basic_format_validation(self, output_file):
        """基本格式驗證"""
        
        print(f"📋 1. 基本格式驗證...")
        
        wb = openpyxl.load_workbook(output_file)
        ws = wb.active
        
        # 檢查關鍵儲存格 - 包含格式驗證
        key_validations = {
            'A1': '公共工程監造報表',
            'A3': '本日天氣：',
            'A4': '工程名稱',
            'G3': '填報日期：',
            'B7': '%',  # 應該包含百分比符號
            'D7': '%',  # 應該包含百分比符號
            'I6': '元'  # 應該包含元字
        }
        
        validation_results = {}
        for cell, expected_pattern in key_validations.items():
            actual_value = ws[cell].value
            if actual_value and expected_pattern in str(actual_value):
                validation_results[cell] = '✅'
                print(f"  ✅ {cell}: {actual_value}")
            else:
                validation_results[cell] = '❌'
                print(f"  ❌ {cell}: {actual_value} (應包含: {expected_pattern})")
                
        wb.close()
        
        success_rate = sum(1 for r in validation_results.values() if r == '✅') / len(validation_results) * 100
        print(f"  🎯 基本格式成功率: {success_rate:.1f}%")
        
        return {
            'success_rate': success_rate,
            'results': validation_results,
            'total_checks': len(key_validations)
        }
    
    def _compare_with_real_file(self, output_file, target_date):
        """與實體檔案比較驗證"""
        
        print(f"📄 2. 與實體檔案比較驗證...")
        
        # 找到對應的實體檔案
        real_file_path = self._find_real_file(target_date)
        
        if not real_file_path:
            print(f"  ⚠️ 找不到對應的實體檔案")
            return {'success_rate': 0, 'comparison_count': 0}
        
        print(f"  📁 實體檔案: {real_file_path}")
        
        try:
            # 載入兩個檔案
            created_wb = openpyxl.load_workbook(output_file)
            created_ws = created_wb.active
            
            real_wb = openpyxl.load_workbook(real_file_path)
            real_ws = self._find_target_sheet(real_wb, target_date)
            
            if not real_ws:
                print(f"  ⚠️ 找不到對應的工作表")
                return {'success_rate': 0, 'comparison_count': 0}
            
            # 比較關鍵儲存格
            comparison_cells = ['A1', 'A3', 'A4', 'B3', 'B4', 'G3', 'B7', 'D7', 'I6']
            matches = 0
            total_comparisons = 0
            
            for cell in comparison_cells:
                created_value = created_ws[cell].value
                real_value = real_ws[cell].value
                
                # 格式化比較 (忽略小差異)
                if self._values_match(created_value, real_value, cell):
                    matches += 1
                    print(f"  ✅ {cell}: 匹配")
                else:
                    print(f"  ❌ {cell}: 創建='{created_value}' vs 實體='{real_value}'")
                
                total_comparisons += 1
            
            created_wb.close()
            real_wb.close()
            
            success_rate = (matches / total_comparisons * 100) if total_comparisons > 0 else 0
            print(f"  🎯 實體比較成功率: {success_rate:.1f}% ({matches}/{total_comparisons})")
            
            return {
                'success_rate': success_rate,
                'matches': matches,
                'total_comparisons': total_comparisons
            }
            
        except Exception as e:
            print(f"  ❌ 實體檔案比較失敗: {e}")
            return {'success_rate': 0, 'comparison_count': 0}
    
    def _format_condition_validation(self, output_file):
        """格式條件驗證"""
        
        print(f"🎨 3. 格式條件驗證...")
        
        wb = openpyxl.load_workbook(output_file)
        ws = wb.active
        
        format_checks = {
            'percentage_format': {
                'cells': ['B7', 'D7'],
                'condition': lambda v: '%' in str(v) and any(c.isdigit() for c in str(v)),
                'description': '百分比格式 (包含%和數字)'
            },
            'currency_format': {
                'cells': ['I6'],
                'condition': lambda v: '元' in str(v) and any(c.isdigit() for c in str(v)),
                'description': '貨幣格式 (包含元和數字)'
            },
            'variable_cells_empty': {
                'cells': ['A10'],
                'condition': lambda v: v is None or str(v).strip() == '',
                'description': '變動格應為空'
            }
        }
        
        format_results = {}
        total_checks = 0
        passed_checks = 0
        
        for check_name, check_data in format_checks.items():
            print(f"  🔍 {check_data['description']}:")
            
            for cell in check_data['cells']:
                cell_value = ws[cell].value
                if check_data['condition'](cell_value):
                    print(f"    ✅ {cell}: {cell_value}")
                    passed_checks += 1
                else:
                    print(f"    ❌ {cell}: {cell_value}")
                
                total_checks += 1
        
        wb.close()
        
        success_rate = (passed_checks / total_checks * 100) if total_checks > 0 else 0
        print(f"  🎯 格式條件成功率: {success_rate:.1f}% ({passed_checks}/{total_checks})")
        
        return {
            'success_rate': success_rate,
            'passed_checks': passed_checks,
            'total_checks': total_checks
        }
    
    def _find_real_file(self, target_date):
        """找到對應的實體檔案"""
        
        # 監造檔案路徑模式
        possible_paths = [
            f"excel_report_converter/file_convert/監造日周月報表/監造日報表/{target_date[:7].replace('-', '.')}/",
            f"excel_report_converter/file_convert/監造報表/"
        ]
        
        for base_path in possible_paths:
            if Path(base_path).exists():
                for file_path in Path(base_path).glob("**(i)*write.xlsx"):
                    return str(file_path)
        
        return None
    
    def _find_target_sheet(self, workbook, target_date):
        """找到目標工作表"""
        
        date_obj = date.fromisoformat(target_date)
        weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        weekday = weekdays[date_obj.weekday()]
        target_sheet_name = f"{target_date}({weekday})"
        
        for sheet_name in workbook.sheetnames:
            if target_sheet_name in sheet_name:
                return workbook[sheet_name]
        
        return None
    
    def _values_match(self, created_value, real_value, cell_address):
        """判斷兩個值是否匹配 (考慮格式差異)"""
        
        if created_value == real_value:
            return True
        
        # 百分比格式特殊處理
        if cell_address in ['B7', 'D7']:
            try:
                # 提取數字部分比較
                created_num = float(''.join(c for c in str(created_value) if c.isdigit() or c == '.'))
                real_num = float(str(real_value)) * 100 if isinstance(real_value, float) else float(str(real_value))
                return abs(created_num - real_num) < 0.1
            except:
                pass
        
        # 貨幣格式特殊處理
        if cell_address == 'I6':
            try:
                created_num = int(''.join(c for c in str(created_value) if c.isdigit()))
                real_num = int(str(real_value)) if str(real_value).isdigit() else int(real_value)
                return created_num == real_num
            except:
                pass
        
        return False
    
    def _comprehensive_evaluation(self, basic_validation, real_file_validation, format_validation):
        """綜合評估"""
        
        print(f"\n📊 綜合評估結果:")
        print(f"=" * 50)
        
        # 計算總體成功率
        total_weight = 3  # 三個驗證項目
        weighted_score = (
            basic_validation['success_rate'] * 0.4 +  # 基本格式 40%
            real_file_validation['success_rate'] * 0.4 +  # 實體比較 40%
            format_validation['success_rate'] * 0.2  # 格式條件 20%
        )
        
        print(f"🎯 基本格式驗證: {basic_validation['success_rate']:.1f}% (權重40%)")
        print(f"📄 實體檔案比較: {real_file_validation['success_rate']:.1f}% (權重40%)")
        print(f"🎨 格式條件驗證: {format_validation['success_rate']:.1f}% (權重20%)")
        print(f"")
        print(f"🏆 總體成功率: {weighted_score:.1f}%")
        
        if weighted_score >= 90:
            print(f"🎉 優秀！報表創建完全成功！")
        elif weighted_score >= 75:
            print(f"✅ 良好！報表創建基本成功！")
        elif weighted_score >= 60:
            print(f"⚠️ 及格！報表需要小幅調整")
        else:
            print(f"❌ 不及格！報表需要大幅修正")
        
        return weighted_score

def main():
    """主函數"""
    
    creator = DailyReportCreator()
    
    # 創建2024-02-04的日報表示例
    output_file = creator.create_daily_report_example("2024-02-04")
    
    print(f"\n💡 使用說明:")
    print(f"1. ✅ 正確範本: excel_report_converter/output/templates/監造最佳單一範本.xlsx")
    print(f"2. ❌ 錯誤範本: excel_report_converter/output/templates/supervision_blank_template_from_db.xlsx (準確率27.2%)")
    print(f"3. 📄 完整報表: {output_file}")
    print(f"4. 🎯 修正後準確率應該大幅提升")
    print(f"5. 可以用Excel開啟查看結果")

if __name__ == '__main__':
    main()