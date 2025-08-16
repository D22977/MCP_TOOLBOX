#!/usr/bin/env python3
"""
分析營造快照資料的A10表格列數
確定監造快照範本需要多少A10列
"""

import sqlite3
from datetime import date

class ConstructionSnapshotA10Analyzer:
    """營造快照A10列數分析器"""
    
    def __init__(self):
        self.db_path = "excel_report_converter/excel_reports.db"
        self.snapshot_dates = ["2024-02-01", "2024-02-15", "2024-02-29"]
    
    def analyze_a10_rows(self):
        """分析營造快照資料的A10列數"""
        
        print("🔍 分析營造快照資料的A10表格列數")
        print("=" * 50)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            max_a10_rows = 0
            snapshot_analysis = {}
            
            for snapshot_date in self.snapshot_dates:
                print(f"\n📅 分析快照日期: {snapshot_date}")
                
                # 構建工作表名稱
                date_obj = date.fromisoformat(snapshot_date)
                weekdays = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
                weekday = weekdays[date_obj.weekday()]
                sheet_name = f"{snapshot_date}({weekday})"
                
                # 查詢營造資料的A10相關列
                cursor.execute("""
                    SELECT cell_address, cell_value
                    FROM complete_cell_data 
                    WHERE sheet_name = ? 
                    AND file_name LIKE '%(c)%'
                    AND cell_address LIKE 'A1%'
                    AND cell_value IS NOT NULL
                    AND cell_value != ''
                    ORDER BY cell_address
                """, (sheet_name,))
                
                a10_rows = cursor.fetchall()
                
                print(f"  📋 找到A1X列: {len(a10_rows)} 個")
                
                # 分析A10相關的列
                a10_related = []
                for cell_address, cell_value in a10_rows:
                    if cell_address.startswith('A1'):
                        row_num = int(cell_address[1:])
                        if row_num >= 10:  # A10及以後的列
                            a10_related.append({
                                'cell': cell_address,
                                'row': row_num,
                                'value': cell_value[:50] + '...' if len(str(cell_value)) > 50 else cell_value
                            })
                
                # 找出最大行號
                if a10_related:
                    max_row_in_date = max(item['row'] for item in a10_related)
                    max_a10_rows = max(max_a10_rows, max_row_in_date)
                    
                    print(f"  📊 A10相關列數: {len(a10_related)}")
                    print(f"  📈 最大行號: A{max_row_in_date}")
                    
                    # 顯示前幾個A10相關列
                    for item in a10_related[:5]:
                        print(f"    {item['cell']}: {item['value']}")
                    
                    if len(a10_related) > 5:
                        print(f"    ... 還有 {len(a10_related) - 5} 個")
                else:
                    print(f"  ❌ 沒有找到A10相關資料")
                
                snapshot_analysis[snapshot_date] = {
                    'sheet_name': sheet_name,
                    'a10_related_count': len(a10_related),
                    'max_row': max_row_in_date if a10_related else 0,
                    'a10_data': a10_related
                }
            
            conn.close()
            
            # 總結分析結果
            print(f"\n📊 分析總結:")
            print(f"  🎯 所有快照日期中最大A10行號: A{max_a10_rows}")
            print(f"  📋 建議監造快照範本A10列數: {max_a10_rows - 9} 列 (A10~A{max_a10_rows})")
            
            # 詳細分析每個快照日期
            print(f"\n📋 各快照日期詳細分析:")
            for snapshot_date, analysis in snapshot_analysis.items():
                print(f"  {snapshot_date}:")
                print(f"    A10相關列數: {analysis['a10_related_count']}")
                print(f"    最大行號: A{analysis['max_row']}")
                
                if analysis['a10_data']:
                    print(f"    內容類型分析:")
                    content_types = {}
                    for item in analysis['a10_data']:
                        content = str(item['value'])
                        if '施工' in content:
                            content_types['施工項目'] = content_types.get('施工項目', 0) + 1
                        elif '材料' in content:
                            content_types['材料相關'] = content_types.get('材料相關', 0) + 1
                        elif '檢查' in content or '檢驗' in content:
                            content_types['檢查檢驗'] = content_types.get('檢查檢驗', 0) + 1
                        else:
                            content_types['其他'] = content_types.get('其他', 0) + 1
                    
                    for content_type, count in content_types.items():
                        print(f"      {content_type}: {count} 項")
            
            return {
                'max_a10_rows': max_a10_rows,
                'recommended_template_rows': max_a10_rows - 9,
                'snapshot_analysis': snapshot_analysis
            }
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")
            return None
    
    def generate_template_recommendation(self, analysis_result):
        """生成範本改造建議"""
        
        if not analysis_result:
            return
        
        max_rows = analysis_result['max_a10_rows']
        template_rows = analysis_result['recommended_template_rows']
        
        print(f"\n💡 監造快照範本改造建議:")
        print(f"=" * 40)
        
        print(f"📋 當前發現:")
        print(f"  營造快照資料最大行號: A{max_rows}")
        print(f"  需要的A10列數: {template_rows} 列")
        
        print(f"\n🔧 範本改造方案:")
        print(f"  1. 擴展監造快照範本到A{max_rows}")
        print(f"  2. 確保A10~A{max_rows}都有適當的格式")
        print(f"  3. 保持A13, A17, A25的特殊處理邏輯")
        
        print(f"\n📝 具體行動:")
        print(f"  1. 載入現有監造快照單一範本")
        print(f"  2. 檢查當前範本的最大行號")
        print(f"  3. 如果不足A{max_rows}，則擴展範本")
        print(f"  4. 複製A10的格式到A11~A{max_rows}")
        print(f"  5. 儲存改造後的範本")
        
        print(f"\n⚠️ 注意事項:")
        print(f"  - 保持原有的固定內容不變")
        print(f"  - 只擴展動態內容區域")
        print(f"  - 確保格式一致性")
        print(f"  - 測試改造後的範本")

def main():
    """主函數"""
    
    print("🔍 營造快照A10列數分析系統")
    print("=" * 50)
    
    analyzer = ConstructionSnapshotA10Analyzer()
    
    # 分析A10列數
    result = analyzer.analyze_a10_rows()
    
    # 生成改造建議
    if result:
        analyzer.generate_template_recommendation(result)
        
        print(f"\n🎯 分析完成！")
        print(f"下一步: 根據建議改造監造快照範本")
    else:
        print(f"❌ 分析失敗，請檢查資料庫連接")

if __name__ == '__main__':
    main()