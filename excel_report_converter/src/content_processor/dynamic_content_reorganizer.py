#!/usr/bin/env python3
"""
動態內容重組器 - 基於111年12月17日vs25日的實際變動模式
核心策略：合併儲存格區域填入，避免影響其他儲存格
"""

import sqlite3
import openpyxl
from datetime import date
from typing import Dict, List, Any, Tuple
import json

class DynamicContentReorganizer:
    """動態內容重組器 - 處理A10~A15區域的內容變動"""
    
    def __init__(self, db_path: str = "excel_report_converter/excel_reports.db"):
        self.db_path = db_path
        
        # 基於實際分析的變動模式
        self.content_zones = {
            'construction_zone': 'A10:J13',  # 施工內容區域
            'material_zone': 'A14:J17',      # 材料管理區域  
            'personnel_zone': 'A18:J21'      # 人員機具區域
        }
        
        # 固定位置（不受動態內容影響）
        self.fixed_positions = {
            'A17': '三、查核材料規格及品質...',
            'A25': '五、其他約定監造事項...'
        }
        
        print(f"🔄 動態內容重組器初始化")
        print(f"  施工區域: {self.content_zones['construction_zone']}")
        print(f"  材料區域: {self.content_zones['material_zone']}")
        print(f"  人員區域: {self.content_zones['personnel_zone']}")
    
    def analyze_content_pattern(self, construction_data: Dict[str, Any]) -> str:
        """分析內容模式 - 基於A10~A15的實際內容"""
        
        a10 = construction_data.get('A10', '')
        a11 = construction_data.get('A11', '')
        a12 = construction_data.get('A12', '')
        a13 = construction_data.get('A13', '')
        a14 = construction_data.get('A14', '')
        a15 = construction_data.get('A15', '')
        
        # 判斷內容模式
        if not a12 and not a13:
            # 17日模式：A12、A13空白
            pattern = 'basic_pattern'
            print(f"  📋 檢測到基礎模式 (如17日)")
        elif a12 and a13:
            # 25日模式：A12、A13有內容
            pattern = 'expanded_pattern'
            print(f"  📈 檢測到擴展模式 (如25日)")
        else:
            # 混合模式
            pattern = 'mixed_pattern'
            print(f"  🔀 檢測到混合模式")
        
        return pattern
    
    def reorganize_construction_content(self, construction_data: Dict[str, Any]) -> Dict[str, Any]:
        """重組營造內容 - 基於實際變動模式"""
        
        pattern = self.analyze_content_pattern(construction_data)
        
        if pattern == 'basic_pattern':
            return self._handle_basic_pattern(construction_data)
        elif pattern == 'expanded_pattern':
            return self._handle_expanded_pattern(construction_data)
        else:
            return self._handle_mixed_pattern(construction_data)
    
    def _handle_basic_pattern(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """處理基礎模式 (如17日)"""
        
        print("  🔧 處理基礎模式...")
        
        reorganized = {
            # 施工內容區域 (A10:J13)
            'construction_zone_content': {
                'A10': data.get('A10', ''),  # 主施工項目
                'A11': data.get('A11', ''),  # 施工詳細內容
                'A12': '',                   # 空白
                'A13': None                  # 快照影響點，設為None
            },
            
            # 材料管理區域 (A14:J17)
            'material_zone_content': {
                'A14': data.get('A14', ''),  # 材料管理標題
                'A15': data.get('A15', ''),  # 材料名稱
                'A16': '',                   # 空白
                'A17': None                  # 快照影響點，設為None
            },
            
            # 人員機具區域 (A18:J21)
            'personnel_zone_content': {
                'A18': '',
                'A19': '',
                'A20': '',
                'A21': data.get('A25', '')   # 人員資料從A25移到A21
            },
            
            'pattern': 'basic_pattern'
        }
        
        print(f"    ✅ 基礎模式重組完成")
        return reorganized
    
    def _handle_expanded_pattern(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """處理擴展模式 (如25日)"""
        
        print("  🔧 處理擴展模式...")
        
        reorganized = {
            # 施工內容區域 (A10:J13) - 內容重組
            'construction_zone_content': {
                'A10': data.get('A10', ''),  # 新的主施工項目
                'A11': data.get('A11', ''),  # 原A10內容下移
                'A12': data.get('A12', ''),  # 新增模板項目
                'A13': data.get('A13', '')   # 新增品質管理 (不是None!)
            },
            
            # 材料管理區域 (A14:J17)
            'material_zone_content': {
                'A14': data.get('A14', ''),  # 新的管理項目
                'A15': data.get('A15', ''),  # 擴展的詳細內容
                'A16': '',                   # 空白
                'A17': None                  # 仍然是快照影響點
            },
            
            # 人員機具區域 (A18:J21)
            'personnel_zone_content': {
                'A18': '',
                'A19': '',
                'A20': '',
                'A21': data.get('A25', '')   # 人員資料
            },
            
            'pattern': 'expanded_pattern'
        }
        
        print(f"    ✅ 擴展模式重組完成")
        return reorganized
    
    def _handle_mixed_pattern(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """處理混合模式"""
        
        print("  🔧 處理混合模式...")
        # 預設使用基礎模式邏輯
        return self._handle_basic_pattern(data)
    
    def fill_merged_cell_zones(self, workbook: openpyxl.Workbook, reorganized_content: Dict[str, Any]) -> bool:
        """填入合併儲存格區域 - 核心填入邏輯"""
        
        print("🎯 填入合併儲存格區域...")
        
        ws = workbook.active
        
        try:
            # 1. 填入施工內容區域 (A10:J13)
            self._fill_zone(ws, 'A10:J13', reorganized_content['construction_zone_content'])
            
            # 2. 填入材料管理區域 (A14:J17)
            self._fill_zone(ws, 'A14:J17', reorganized_content['material_zone_content'])
            
            # 3. 填入人員機具區域 (A18:J21)
            self._fill_zone(ws, 'A18:J21', reorganized_content['personnel_zone_content'])
            
            # 4. 處理固定位置 (A17, A25)
            self._handle_fixed_positions(ws, reorganized_content)
            
            print(f"  ✅ 所有區域填入完成")
            return True
            
        except Exception as e:
            print(f"  ❌ 填入失敗: {e}")
            return False
    
    def _fill_zone(self, worksheet, zone_range: str, zone_content: Dict[str, Any]):
        """填入指定區域"""
        
        print(f"    📝 填入區域: {zone_range}")
        
        for cell_ref, content in zone_content.items():
            if content is not None:  # None表示快照影響，不填入
                if content != '':    # 空字串也要填入（清空儲存格）
                    worksheet[cell_ref].value = content
                    print(f"      {cell_ref}: {str(content)[:30]}...")
                else:
                    worksheet[cell_ref].value = None
                    print(f"      {cell_ref}: (清空)")
            else:
                print(f"      {cell_ref}: (快照影響，略過)")
    
    def _handle_fixed_positions(self, worksheet, reorganized_content: Dict[str, Any]):
        """處理固定位置 A17, A25"""
        
        print(f"    🔒 處理固定位置...")
        
        pattern = reorganized_content.get('pattern', 'basic_pattern')
        
        # A17處理
        if reorganized_content['material_zone_content']['A17'] is None:
            # 快照影響，填入固定標題
            worksheet['A17'].value = self.fixed_positions['A17']
            print(f"      A17: 填入固定標題")
        else:
            # 保持原內容
            print(f"      A17: 保持原內容")
        
        # A25處理
        worksheet['A25'].value = self.fixed_positions['A25']
        print(f"      A25: 填入固定標題")
    
    def validate_no_interference(self, workbook: openpyxl.Workbook, original_data: Dict[str, Any]) -> Dict[str, bool]:
        """驗證沒有干擾其他儲存格"""
        
        print("🔍 驗證儲存格干擾...")
        
        ws = workbook.active
        validation_results = {}
        
        # 檢查關鍵固定儲存格
        critical_cells = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A22', 'A23', 'A24', 'A26']
        
        for cell_ref in critical_cells:
            current_value = ws[cell_ref].value
            original_value = original_data.get(cell_ref)
            
            if current_value == original_value:
                validation_results[cell_ref] = True
                print(f"  ✅ {cell_ref}: 未受影響")
            else:
                validation_results[cell_ref] = False
                print(f"  ⚠️ {cell_ref}: 可能受影響")
        
        interference_count = sum(1 for result in validation_results.values() if not result)
        print(f"  📊 干擾檢測: {interference_count}/{len(critical_cells)} 個儲存格可能受影響")
        
        return validation_results
    
    def create_reorganized_template(self, template_date: str, construction_data: Dict[str, Any]) -> openpyxl.Workbook:
        """創建重組後的範本"""
        
        print(f"🏗️ 創建重組範本 (基於 {template_date})")
        
        # 1. 載入基礎範本
        base_template = self._load_base_template(template_date)
        if not base_template:
            return None
        
        # 2. 重組營造內容
        reorganized_content = self.reorganize_construction_content(construction_data)
        
        # 3. 填入合併儲存格區域
        success = self.fill_merged_cell_zones(base_template, reorganized_content)
        
        if success:
            # 4. 驗證無干擾
            original_data = self._get_original_template_data(template_date)
            validation_results = self.validate_no_interference(base_template, original_data)
            
            print(f"  ✅ 重組範本創建完成")
            return base_template
        else:
            print(f"  ❌ 重組範本創建失敗")
            return None
    
    def _load_base_template(self, template_date: str) -> openpyxl.Workbook:
        """載入基礎範本"""
        
        try:
            # 這裡應該從資料庫或檔案載入範本
            # 暫時創建一個簡單的工作簿
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = f"{template_date}(監造)"
            
            # 設定基本結構
            ws['A1'].value = "公共工程監造報表"
            ws['A17'].value = self.fixed_positions['A17']
            ws['A25'].value = self.fixed_positions['A25']
            
            print(f"  📊 載入基礎範本: {template_date}")
            return wb
            
        except Exception as e:
            print(f"  ❌ 載入基礎範本失敗: {e}")
            return None
    
    def _get_original_template_data(self, template_date: str) -> Dict[str, Any]:
        """獲取原始範本資料"""
        
        # 這裡應該從資料庫獲取原始範本資料
        # 暫時返回基本資料
        return {
            'A1': "公共工程監造報表",
            'A17': self.fixed_positions['A17'],
            'A25': self.fixed_positions['A25']
        }

def main():
    """測試動態內容重組器"""
    
    print("🧪 測試動態內容重組器")
    print("=" * 50)
    
    reorganizer = DynamicContentReorganizer()
    
    # 測試17日基礎模式
    construction_data_17 = {
        'A10': '甲.壹.三.(九) 場鑄結構混凝土用模板，普通模板，(建築，建築物)',
        'A11': '1.C棟鋼筋組立。\n2.C棟水電管材預埋。\n3.C棟模版施做。',
        'A12': '',
        'A13': '',
        'A14': '二、工地材料管理概況(含約定之重要材料使用狀況及數量等)：',
        'A15': '材料名稱',
        'A25': '體力工'
    }
    
    print("\n📅 測試17日基礎模式:")
    reorganized_17 = reorganizer.reorganize_construction_content(construction_data_17)
    template_17 = reorganizer.create_reorganized_template("2022-12-17", construction_data_17)
    
    # 測試25日擴展模式
    construction_data_25 = {
        'A10': '甲.壹.三.(八) 鋼筋，SD420，連工帶料',
        'A11': '甲.壹.三.(九) 場鑄結構混凝土用模板，普通模板，(建築，建築物)',
        'A12': '甲.壹.三.(十) 場鑄結構混凝土用模板，清水模板',
        'A13': '甲.壹.十二.(一) 品質管理，品質管理費',
        'A14': '甲.壹.十三.(一) 職業安全衛生',
        'A15': '1.C棟鋼筋組立。\n2.C棟水電管材預埋。\n3.C棟模版施做。\n4.A棟模板組立。',
        'A25': '鋼筋工'
    }
    
    print("\n📅 測試25日擴展模式:")
    reorganized_25 = reorganizer.reorganize_construction_content(construction_data_25)
    template_25 = reorganizer.create_reorganized_template("2022-12-25", construction_data_25)
    
    # 儲存測試結果
    if template_17:
        template_17.save("excel_report_converter/output/動態重組測試_17日.xlsx")
        print(f"📁 17日測試檔案已儲存")
    
    if template_25:
        template_25.save("excel_report_converter/output/動態重組測試_25日.xlsx")
        print(f"📁 25日測試檔案已儲存")
    
    print(f"\n✅ 動態內容重組測試完成！")

if __name__ == "__main__":
    main()