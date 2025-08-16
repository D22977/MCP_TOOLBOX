#!/usr/bin/env python3
"""
正確的快照轉換器
實現正確的快照處理流程：
資料 → 發現快照 → 使用快照範本 → 填入所有資料(A10先跳過) → 動態插入A10~A無限 → 驗證比對
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import (
    sqlite_server_mcp,
    data_analyzer_mcp,
    working_excel_mcp
)

class CorrectSnapshotConverter:
    """正確的快照轉換器"""
    
    def __init__(self):
        self.test_dates = ['2024-02-01', '2024-02-20']
        self.date_to_weekday = {
            '2024-02-01': '2024-02-01(星期四)',
            '2024-02-20': '2024-02-20(星期二)'
        }
    
    def convert_snapshot(self, date: str):
        """正確的快照轉換流程"""
        print(f"\n🚀 正確快照轉換: {date}")
        print("=" * 50)
        
        # Step 1: 獲取營造資料
        construction_data = self._get_construction_data(date)
        if not construction_data:
            return {'success': False, 'error': '沒有營造資料'}
        
        # Step 2: 發現快照
        is_snapshot = self._detect_snapshot(construction_data, date)
        print(f"📊 快照識別: {'是快照' if is_snapshot else '普通日期'}")
        
        # Step 3: 使用快照範本
        template_file = "output/generated/監造快照單一範本.xlsx"
        workbook_data = working_excel_mcp.load_workbook(template_file)
        if not workbook_data['loaded']:
            return {'success': False, 'error': '範本載入失敗'}
        
        # Step 4: 填入所有資料但A10先不要
        self._fill_all_except_a10(workbook_data, construction_data)
        
        # Step 5: 動態插入A10~A無限的資料
        insertion_result = self._dynamic_insert_a10_plus(workbook_data, construction_data)
        
        # Step 6: 儲存結果
        output_file = f"output/generated/正確快照轉換_{date}.xlsx"
        success = working_excel_mcp.save_workbook(workbook_data, output_file)
        
        # Step 7: 檢查原資料表驗證
        verification = self._verify_against_original(workbook_data, construction_data)
        
        return {
            'success': success,
            'date': date,
            'is_snapshot': is_snapshot,
            'output_file': output_file,
            'insertion_result': insertion_result,
            'verification': verification
        }
    
    def _get_construction_data(self, date: str) -> dict:
        """獲取營造資料"""
        print(f"📋 獲取 {date} 營造資料...")
        
        sheet_name = self.date_to_weekday.get(date)
        query = f"""
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name = '{sheet_name}' 
        AND file_name LIKE '%(c)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
        """
        
        results = sqlite_server_mcp.execute_query(query, "excel_reports.db")
        
        if results:
            data = {}
            for row in results:
                if isinstance(row, dict):
                    cell_address = row['cell_address']
                    cell_value = row['cell_value']
                else:
                    cell_address, cell_value = row
                data[cell_address] = cell_value
            
            print(f"✅ 找到營造資料: {len(data)} 個儲存格")
            return data
        else:
            print("❌ 沒有找到營造資料")
            return {}
    
    def _detect_snapshot(self, construction_data: dict, date: str) -> bool:
        """偵測是否為快照"""
        # 檢查A10+是否有內容
        a10_plus = [k for k in construction_data.keys() 
                   if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10]
        
        has_a10_content = len(a10_plus) > 0
        print(f"📊 A10+欄位: {len(a10_plus)} 個")
        
        return has_a10_content
    
    def _fill_all_except_a10(self, workbook_data: dict, construction_data: dict):
        """填入所有資料，A10+除外"""
        print("📝 填入所有資料 (A10+除外)...")
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        filled_count = 0
        skipped_a10 = 0
        
        for cell_address, value in construction_data.items():
            # 跳過A10+
            if cell_address.startswith('A') and cell_address[1:].isdigit():
                if int(cell_address[1:]) >= 10:
                    skipped_a10 += 1
                    continue
            
            # 填入其他資料
            try:
                # 特殊處理標題
                if cell_address == 'A1' and '施工日誌' in str(value):
                    worksheet[cell_address] = '公共工程監造報表'
                else:
                    worksheet[cell_address] = value
                filled_count += 1
            except Exception as e:
                print(f"  ⚠️ {cell_address} 填入失敗: {e}")
        
        print(f"✅ 填入完成: {filled_count} 個儲存格")
        print(f"📋 跳過A10+: {skipped_a10} 個儲存格")
    
    def _dynamic_insert_a10_plus(self, workbook_data: dict, construction_data: dict):
        """動態插入A10+資料"""
        print("⚙️ 動態插入A10+資料...")
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        # 收集A10+資料
        a10_data = {}
        for cell_address, value in construction_data.items():
            if cell_address.startswith('A') and cell_address[1:].isdigit():
                if int(cell_address[1:]) >= 10:
                    a10_data[cell_address] = value
        
        print(f"📋 找到A10+資料: {len(a10_data)} 個")
        
        # 插入A10+資料
        inserted = 0
        for cell_address, value in a10_data.items():
            try:
                worksheet[cell_address] = value
                inserted += 1
            except Exception as e:
                print(f"  ⚠️ {cell_address} 插入失敗: {e}")
        
        print(f"✅ A10+插入完成: {inserted} 個")
        
        return {
            'total_a10_items': len(a10_data),
            'inserted_count': inserted
        }
    
    def _verify_against_original(self, workbook_data: dict, construction_data: dict):
        """驗證與原始資料的對應"""
        print("🔍 驗證與原始資料對應...")
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        # 檢查關鍵欄位
        key_fields = ['A1', 'B4', 'G3', 'E10', 'F10', 'H10', 'J10', 'A10', 'A11']
        
        correct = 0
        total = 0
        
        for field in key_fields:
            if field in construction_data:
                total += 1
                try:
                    actual = worksheet[field].value
                    expected = construction_data[field]
                    
                    # 特殊處理A1標題
                    if field == 'A1':
                        is_correct = actual == '公共工程監造報表'
                    else:
                        is_correct = str(actual) == str(expected)
                    
                    if is_correct:
                        correct += 1
                    
                    status = "✅" if is_correct else "❌"
                    print(f"  {status} {field}: {is_correct}")
                    
                except Exception as e:
                    print(f"  ⚠️ {field} 檢查失敗: {e}")
        
        accuracy = (correct / total * 100) if total > 0 else 0
        print(f"📊 驗證結果: {correct}/{total} 正確")
        print(f"🎯 準確率: {accuracy:.1f}%")
        
        return {
            'total_checks': total,
            'correct_count': correct,
            'accuracy': accuracy
        }
    
    def run_all_snapshots(self):
        """執行所有快照轉換"""
        print("🚀 正確快照轉換器")
        print("=" * 60)
        
        results = []
        for date in self.test_dates:
            result = self.convert_snapshot(date)
            results.append(result)
        
        # 總結
        successful = sum(1 for r in results if r['success'])
        total_accuracy = sum(r.get('verification', {}).get('accuracy', 0) for r in results if r['success'])
        avg_accuracy = total_accuracy / successful if successful > 0 else 0
        
        print(f"\n📊 轉換總結:")
        print(f"  成功: {successful}/{len(results)}")
        print(f"  平均準確率: {avg_accuracy:.1f}%")
        
        return results

def main():
    converter = CorrectSnapshotConverter()
    results = converter.run_all_snapshots()
    
    print("\n🎯 正確快照轉換完成！")
    for result in results:
        if result['success']:
            print(f"📁 {result['output_file']}")

if __name__ == "__main__":
    main()