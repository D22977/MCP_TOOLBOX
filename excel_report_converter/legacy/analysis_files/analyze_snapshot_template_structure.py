#!/usr/bin/env python3
"""
分析監造快照範本的結構
了解合併儲存格的用途
"""

import openpyxl
from pathlib import Path

class SnapshotTemplateStructureAnalyzer:
    """快照範本結構分析器"""
    
    def __init__(self):
        self.output_dir = Path("excel_report_converter/output")
        self.template_path = self.output_dir / "監造快照單一範本.xlsx"
    
    def analyze_template_structure(self):
        """分析範本結構"""
        
        print("🔍 分析監造快照範本結構")
        print("=" * 50)
        
        if not self.template_path.exists():
            print(f"❌ 找不到範本: {self.template_path}")
            return
        
        try:
            wb = openpyxl.load_workbook(self.template_path)
            ws = wb.active
            
            print(f"📄 載入範本: {self.template_path.name}")
            print(f"📊 範本範圍: {ws.max_row} 行 x {ws.max_column} 列")
            
            # 分析合併儲存格
            merged_ranges = list(ws.merged_cells.ranges)
            print(f"\n📋 合併儲存格分析 (共 {len(merged_ranges)} 個):")
            
            a10_to_a19_merges = []
            
            for i, merged_range in enumerate(merged_ranges, 1):
                range_str = str(merged_range)
                
                # 檢查是否涉及A10~A19
                involves_a10_a19 = False
                for row in range(10, 20):
                    if f'A{row}' in merged_range:
                        involves_a10_a19 = True
                        break
                
                if involves_a10_a19:
                    a10_to_a19_merges.append(merged_range)
                    
                    # 獲取合併範圍的內容
                    top_left = merged_range.min_row, merged_range.min_col
                    cell = ws.cell(top_left[0], top_left[1])
                    content = cell.value if cell.value else "(空)"
                    
                    print(f"  {i:2d}. {range_str:<12} - {content[:50]}...")
            
            print(f"\n🎯 涉及A10~A19的合併儲存格: {len(a10_to_a19_merges)} 個")
            
            # 詳細分析A10~A19區域
            print(f"\n📋 A10~A19區域詳細分析:")
            
            for row in range(10, 20):
                cell_ref = f'A{row}'
                cell = ws[cell_ref]
                
                # 檢查是否在合併範圍內
                merged_info = None
                for merged_range in a10_to_a19_merges:
                    if cell_ref in merged_range:
                        merged_info = str(merged_range)
                        break
                
                # 獲取內容
                content = cell.value if cell.value else "(空)"
                
                print(f"  {cell_ref}: {content[:40]:<40} | 合併: {merged_info or '無'}")
            
            # 分析這些合併儲存格的用途
            print(f"\n💡 合併儲存格用途分析:")
            
            purpose_analysis = {
                'A11:J13': '可能是施工內容區域',
                'A14:J14': '可能是材料管理標題',
                'A15:J17': '可能是材料管理內容區域',
                'A18:J18': '可能是人員機具標題',
                'A19:J21': '可能是人員機具內容區域'
            }
            
            for merge_range, purpose in purpose_analysis.items():
                for merged_range in a10_to_a19_merges:
                    if str(merged_range) == merge_range:
                        # 獲取實際內容
                        top_left = merged_range.min_row, merged_range.min_col
                        cell = ws.cell(top_left[0], top_left[1])
                        actual_content = cell.value if cell.value else "(空)"
                        
                        print(f"  {merge_range}: {purpose}")
                        print(f"    實際內容: {actual_content}")
                        break
            
            # 建議
            print(f"\n🔧 範本修正建議:")
            print(f"  1. A10~A19已經是合併儲存格，有特定用途")
            print(f"  2. 不需要複製A10格式，而是要了解每個合併區域的用途")
            print(f"  3. 營造快照資料需要填入到對應的合併區域中")
            print(f"  4. 建議保持現有的合併結構，只調整內容填入邏輯")
            
            wb.close()
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")

def main():
    """主函數"""
    
    print("🔍 監造快照範本結構分析系統")
    print("=" * 50)
    
    analyzer = SnapshotTemplateStructureAnalyzer()
    analyzer.analyze_template_structure()
    
    print(f"\n🎯 分析完成！")
    print(f"現在了解了範本的合併儲存格結構")

if __name__ == '__main__':
    main()