#!/usr/bin/env python3
"""
動態施工項目插入器 - 正確的位移邏輯
處理快照日期時A10~A16項目的動態插入邏輯

重要：A10以下都會變動！
如果插入A11, A13，原本的A12, A14, A15, A16, A17... 全部都要往下位移
"""

from typing import Dict, List, Any, Optional

class DynamicConstructionItemInserter:
    """動態施工項目插入器"""
    
    def __init__(self):
        self.target_rows = list(range(10, 17))  # A10~A16
        self.columns = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
    
    def detect_existing_items(self, source_data: Dict[str, Any]) -> Dict[int, Dict[str, Any]]:
        """偵測A10~A16哪些項目存在"""
        print("🔍 偵測A10~A16項目存在情況")
        
        existing_items = {}
        
        for row in self.target_rows:
            row_data = {}
            has_data = False
            
            # 檢查這一行是否有資料
            for col in self.columns:
                cell_address = f"{col}{row}"
                if cell_address in source_data and source_data[cell_address]:
                    row_data[col] = source_data[cell_address]
                    has_data = True
                else:
                    row_data[col] = ""
            
            if has_data:
                existing_items[row] = row_data
                print(f"  ✅ A{row}: 有資料")
        
        print(f"📊 總共找到 {len(existing_items)} 個有資料的項目")
        return existing_items
    
    def execute_dynamic_insertion(self, existing_items: Dict[int, Dict[str, Any]], 
                                target_template: Dict[str, Any]) -> Dict[str, Any]:
        """執行動態插入 - A10以下都會變動"""
        print("⚙️ 執行動態插入 (A10以下都會變動)")
        
        result_template = target_template.copy()
        items_to_insert = sorted(existing_items.keys())
        
        if not items_to_insert:
            return {
                'success': True,
                'template_after_insertion': result_template,
                'inserted_items': [],
                'message': 'no_items_to_insert'
            }
        
        print(f"  📋 要插入的項目: {items_to_insert}")
        
        # 1. 先位移A10以下的所有現有內容
        displaced_cells = self._displace_content_from_a10(result_template, items_to_insert)
        print(f"  🔄 位移了 {len(displaced_cells)} 個儲存格")
        
        # 2. 插入新的項目資料
        inserted_count = 0
        for row in items_to_insert:
            row_data = existing_items[row]
            
            for col in self.columns:
                cell_address = f"{col}{row}"
                if row_data[col]:  # 只插入有資料的儲存格
                    result_template[cell_address] = row_data[col]
                    inserted_count += 1
            
            print(f"  ➕ 插入A{row}行資料")
        
        # 3. 生成插入結果報告
        insertion_result = {
            'success': True,
            'template_after_insertion': result_template,
            'inserted_items': items_to_insert,
            'inserted_cells_count': inserted_count,
            'displaced_cells_count': len(displaced_cells),
            'total_cells_after': len(result_template),
            'displacement_details': displaced_cells
        }
        
        print(f"✅ 動態插入完成:")
        print(f"  插入項目: {insertion_result['inserted_items']}")
        print(f"  插入儲存格: {insertion_result['inserted_cells_count']} 個")
        print(f"  位移儲存格: {insertion_result['displaced_cells_count']} 個")
        
        return insertion_result
    
    def _displace_content_from_a10(self, template: Dict[str, Any], 
                                  items_to_insert: List[int]) -> List[str]:
        """
        位移A10以下的內容 - 正確的位移邏輯
        
        邏輯：
        - 如果插入A11, A13，那麼原本的A12要變成A14，A14要變成A16等等
        - 每個原有儲存格根據前面插入了多少個項目來決定位移量
        """
        displaced_cells = []
        
        print(f"  🔄 開始位移A10以下內容，插入項目: {items_to_insert}")
        
        # 找出所有A10以下的儲存格
        cells_to_displace = []
        for cell_address in template.keys():
            if len(cell_address) >= 2:
                try:
                    row_num = int(cell_address[1:])
                    if row_num >= 10:  # A10以下
                        cells_to_displace.append((cell_address, row_num))
                except:
                    continue
        
        # 按行號排序，從大到小處理 (避免覆蓋)
        cells_to_displace.sort(key=lambda x: x[1], reverse=True)
        
        # 計算每個儲存格的新位置
        for cell_address, old_row in cells_to_displace:
            col = cell_address[0]
            
            # 計算這個儲存格需要位移多少行
            # 位移量 = 在這個位置之前或相同位置插入的項目數量
            displacement = sum(1 for insert_row in items_to_insert if insert_row <= old_row)
            
            if displacement > 0:
                new_row = old_row + displacement
                new_address = f"{col}{new_row}"
                
                # 移動資料
                template[new_address] = template[cell_address]
                del template[cell_address]
                
                displaced_cells.append(f"{cell_address} → {new_address}")
                print(f"    {cell_address} → {new_address} (位移+{displacement})")
        
        return displaced_cells
    
    def process_snapshot_insertion(self, construction_data: Dict[str, Any], 
                                 supervision_template: Dict[str, Any]) -> Dict[str, Any]:
        """處理快照插入的完整流程"""
        print("🚀 開始快照動態插入流程")
        print("=" * 50)
        
        # Step 1: 偵測存在的項目
        existing_items = self.detect_existing_items(construction_data)
        
        if not existing_items:
            print("⚠️ 沒有找到A10~A16項目，使用原始範本")
            return {
                'success': True,
                'template_after_insertion': supervision_template,
                'inserted_items': [],
                'message': 'no_items_to_insert'
            }
        
        # Step 2: 執行動態插入 (包含位移)
        insertion_result = self.execute_dynamic_insertion(existing_items, supervision_template)
        
        print("🎯 快照動態插入流程完成")
        return insertion_result


def test_dynamic_insertion():
    """測試動態插入功能 - 正確的位移邏輯"""
    print("🧪 測試動態施工項目插入器 (正確位移邏輯)")
    print("=" * 60)
    
    # 初始化插入器
    inserter = DynamicConstructionItemInserter()
    
    # 模擬營造報表資料 (有A10, A11, A13項目)
    construction_data = {
        # A10行資料
        'A10': '鋼筋綁紮作業',
        'B10': '進度80%',
        'C10': '品質良好',
        
        # A11行資料
        'A11': '模板組立',
        'B11': '進度60%',
        'C11': '檢查中',
        
        # A13行資料 (跳過A12)
        'A13': '混凝土澆置',
        'B13': '準備中',
        'C13': '材料到位',
    }
    
    # 模擬監造報表範本 (原本有A12, A14, A17等內容)
    supervision_template = {
        'A1': '公共工程監造報表',
        'A2': '工程名稱',
        'A12': '原本A12內容',  # 這個會被位移
        'A14': '原本A14內容',  # 這個會被位移
        'A15': '原本A15內容',  # 這個會被位移
        'A17': '工別',         # 這個會被位移
        'A18': '現場工程師',   # 這個會被位移
        'A25': '其他事項'      # 這個會被位移
    }
    
    print("📊 測試資料:")
    print(f"  營造資料: {len(construction_data)} 個儲存格")
    print(f"  監造範本: {len(supervision_template)} 個儲存格")
    print(f"  要插入: A10, A11, A13")
    
    # 執行動態插入
    result = inserter.process_snapshot_insertion(construction_data, supervision_template)
    
    # 顯示結果
    if result['success']:
        print(f"\n✅ 插入成功!")
        print(f"  插入項目: {result['inserted_items']}")
        print(f"  最終儲存格數: {result.get('total_cells_after', 0)}")
        
        # 顯示插入後的A10~A20區域
        print(f"\n📋 插入後的A10~A20區域:")
        final_template = result['template_after_insertion']
        for row in range(10, 21):
            cell_a = f"A{row}"
            if cell_a in final_template:
                print(f"  A{row}: {final_template[cell_a]}")
        
        # 顯示位移詳情
        if 'displacement_details' in result:
            print(f"\n📍 位移詳情:")
            for detail in result['displacement_details'][:10]:  # 只顯示前10個
                print(f"  {detail}")
    else:
        print(f"❌ 插入失敗")


if __name__ == "__main__":
    test_dynamic_insertion()