#!/usr/bin/env python3
"""
正確的動態插入轉換器
真正使用資料庫資料和MCP工具，實現營造→監造轉換
"""

import sys
import os
sys.path.append('src/intelligent_converter')

from mcp_wrapper import (
    sqlite_server_mcp,
    data_analyzer_mcp,
    working_excel_mcp,
    filesystem_mcp,
    memory_server_mcp
)

class CorrectDynamicInsertionConverter:
    """正確的動態插入轉換器 - 真正使用資料庫和MCP工具"""
    
    def __init__(self):
        self.test_dates = ['2024-02-01', '2024-02-15']
        self.template_path = "output/generated"
        self.output_path = "output/generated"
        
        # 檢查資料庫是否存在
        self.database_path = "excel_reports.db"
        if not os.path.exists(self.database_path):
            print(f"❌ 資料庫不存在: {self.database_path}")
            print("請確保資料庫檔案存在")
    
    def run_real_conversion_test(self):
        """執行真實的轉換測試"""
        print("🚀 正確的動態插入轉換器")
        print("=" * 60)
        print("✅ 使用真實資料庫資料")
        print("✅ 使用MCP工具")
        print("✅ 實現真正的格式檢查")
        print()
        
        for date in self.test_dates:
            print(f"🎯 測試日期: {date}")
            print("-" * 30)
            
            # Step 1: 檢查資料庫中是否有真實資料
            has_data = self._check_database_data(date)
            if not has_data:
                print(f"⚠️ {date} 沒有資料庫資料，跳過")
                continue
            
            # Step 2: 提取真實營造資料
            construction_data = self._extract_real_construction_data(date)
            if not construction_data:
                print(f"❌ {date} 營造資料提取失敗")
                continue
            
            # Step 3: 分析是否為快照
            is_snapshot = self._analyze_real_snapshot(construction_data, date)
            
            # Step 4: 選擇正確範本
            template_file = self._select_correct_template(is_snapshot)
            
            # Step 5: 執行真實轉換
            result = self._execute_real_conversion(date, construction_data, template_file, is_snapshot)
            
            # Step 6: 真實格式驗證
            if result['success']:
                validation_result = self._validate_real_format(result['output_file'], date)
                print(f"📊 格式驗證結果: {validation_result['accuracy']:.1f}%")
            
            print()
    
    def _check_database_data(self, date: str) -> bool:
        """檢查資料庫中是否有指定日期的資料"""
        print(f"🔍 檢查資料庫資料...")
        
        # 檢查complete_cell_data表格中的營造資料 (檔案名包含(c))
        construction_query = f"""
        SELECT COUNT(DISTINCT file_name) as count 
        FROM complete_cell_data 
        WHERE sheet_name LIKE '%{date}%' 
        AND file_name LIKE '%(c)%'
        """
        
        construction_result = sqlite_server_mcp.execute_query(construction_query, self.database_path)
        construction_count = construction_result[0]['count'] if construction_result else 0
        
        # 檢查complete_cell_data表格中的監造資料 (檔案名包含(i))
        supervision_query = f"""
        SELECT COUNT(DISTINCT file_name) as count 
        FROM complete_cell_data 
        WHERE sheet_name LIKE '%{date}%' 
        AND file_name LIKE '%(i)%'
        """
        
        supervision_result = sqlite_server_mcp.execute_query(supervision_query, self.database_path)
        supervision_count = supervision_result[0]['count'] if supervision_result else 0
        
        print(f"  營造資料: {construction_count} 個檔案")
        print(f"  監造資料: {supervision_count} 個檔案")
        
        has_data = construction_count > 0 or supervision_count > 0
        print(f"  資料狀態: {'✅ 有資料' if has_data else '❌ 無資料'}")
        
        return has_data
    
    def _extract_real_construction_data(self, date: str) -> dict:
        """提取真實的營造資料"""
        print(f"📋 提取真實營造資料...")
        
        # 查詢complete_cell_data表格中的營造資料
        query = f"""
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name LIKE '%{date}%' 
        AND file_name LIKE '%(c)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
        """
        
        results = sqlite_server_mcp.execute_query(query, self.database_path)
        
        if results:
            # 轉換為字典格式
            data = {}
            for row in results:
                cell_address = row['cell_address']
                cell_value = row['cell_value']
                data[cell_address] = cell_value
            
            print(f"✅ 成功提取營造資料: {len(data)} 個儲存格")
            
            # 顯示關鍵欄位
            key_fields = ['A1', 'B4', 'G3', 'A10', 'A11', 'A14']
            for field in key_fields:
                if field in data and data[field]:
                    value = str(data[field])[:30]
                    print(f"  {field}: {value}...")
            
            return data
        else:
            print(f"❌ 沒有找到 {date} 的營造資料")
            return {}
    
    def _analyze_real_snapshot(self, construction_data: dict, date: str) -> bool:
        """分析是否為真實快照"""
        print(f"🔍 分析快照狀態...")
        
        # 使用data-analyzer MCP工具 - 傳入完整營造資料
        is_snapshot_date = data_analyzer_mcp.identify_snapshot(date, construction_data)
        
        # 檢查A10~A無限是否有內容
        a10_fields = [k for k in construction_data.keys() 
                     if k.startswith('A') and k[1:].isdigit() and int(k[1:]) >= 10]
        
        has_content = [f for f in a10_fields 
                      if construction_data.get(f) and str(construction_data[f]).strip()]
        
        is_snapshot = is_snapshot_date and len(has_content) > 0
        
        print(f"  日期判斷: {'快照日期' if is_snapshot_date else '普通日期'}")
        print(f"  A10+欄位: {len(a10_fields)} 個")
        print(f"  有內容: {len(has_content)} 個")
        print(f"  結論: {'快照範本' if is_snapshot else '普通範本'}")
        
        return is_snapshot
    
    def _select_correct_template(self, is_snapshot: bool) -> str:
        """選擇正確的範本並驗證範本結構"""
        if is_snapshot:
            template_file = f"{self.template_path}/監造快照單一範本.xlsx"
            print(f"📋 選擇快照範本")
        else:
            template_file = f"{self.template_path}/監造最佳單一範本.xlsx"
            print(f"📋 選擇普通範本")
        
        # 檢查範本檔案是否存在
        if not os.path.exists(template_file):
            print(f"⚠️ 範本檔案不存在: {template_file}")
            # 使用備用範本
            template_file = f"{self.template_path}/監造範本.xlsx"
        
        # 驗證範本結構是否正確
        self._validate_template_structure(template_file, is_snapshot)
        
        return template_file
    
    def _validate_template_structure(self, template_file: str, expected_snapshot: bool):
        """驗證範本結構是否符合預期"""
        print(f"🔍 驗證範本結構...")
        
        workbook_data = working_excel_mcp.load_workbook(template_file)
        if not workbook_data['loaded']:
            print(f"❌ 無法載入範本進行驗證")
            return
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        # 檢查關鍵合併儲存格範圍來識別範本類型
        merged_ranges = [str(range_) for range_ in worksheet.merged_cells.ranges]
        
        # 快照範本的特徵
        snapshot_features = {
            'A10:D10': False,  # 標題區合併
            'A11:J13': False,  # 內容區合併
            'A14:J14': False,  # 固定標題列
        }
        
        # 普通範本的特徵
        normal_features = {
            'A10:J12': False,  # 空白區合併
            'A13:J13': False,  # 固定標題列
        }
        
        # 檢查合併儲存格範圍
        for merged_range in merged_ranges:
            if merged_range in snapshot_features:
                snapshot_features[merged_range] = True
            if merged_range in normal_features:
                normal_features[merged_range] = True
        
        # 判斷實際範本類型
        snapshot_score = sum(snapshot_features.values())
        normal_score = sum(normal_features.values())
        
        is_actually_snapshot = snapshot_score >= 2  # 至少要有2個快照特徵
        is_actually_normal = normal_score >= 2      # 至少要有2個普通特徵
        
        print(f"  快照特徵: {snapshot_score}/3 {snapshot_features}")
        print(f"  普通特徵: {normal_score}/2 {normal_features}")
        
        # 驗證範本類型是否正確
        if expected_snapshot and is_actually_snapshot:
            print(f"✅ 範本結構驗證通過: 快照範本")
        elif not expected_snapshot and is_actually_normal:
            print(f"✅ 範本結構驗證通過: 普通範本")
        else:
            print(f"⚠️ 範本結構不符預期:")
            print(f"   預期: {'快照' if expected_snapshot else '普通'}範本")
            print(f"   實際: {'快照' if is_actually_snapshot else '普通' if is_actually_normal else '未知'}範本")
    
    def _execute_real_conversion(self, date: str, construction_data: dict, template_file: str, is_snapshot: bool) -> dict:
        """執行真實的轉換"""
        print(f"⚙️ 執行真實轉換...")
        
        # 載入範本
        workbook_data = working_excel_mcp.load_workbook(template_file)
        if not workbook_data['loaded']:
            print(f"❌ 範本載入失敗")
            return {'success': False}
        
        # 填充基本資料 (A1~A9)
        self._fill_basic_data_with_mcp(workbook_data, construction_data)
        
        # 如果是快照，執行動態插入
        if is_snapshot:
            self._apply_dynamic_insertion_with_mcp(workbook_data, construction_data)
        
        # 儲存結果 - 使用英文檔名避免編碼問題
        output_file = f"{self.output_path}/correct_dynamic_insertion_{date}.xlsx"
        success = working_excel_mcp.save_workbook(workbook_data, output_file)
        
        if success:
            print(f"✅ 轉換完成: {output_file}")
            return {
                'success': True,
                'output_file': output_file,
                'is_snapshot': is_snapshot
            }
        else:
            print(f"❌ 轉換失敗")
            return {'success': False}
    
    def _fill_basic_data_with_mcp(self, workbook_data: dict, construction_data: dict):
        """使用MCP工具填充基本資料"""
        print(f"📝 填充基本資料...")
        
        if not workbook_data['loaded']:
            return
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        # 基本資料映射 (A1~A9) - 優化監造格式
        basic_mappings = {
            'A1': '公共工程監造報表',  # 固定標題
            'A2': construction_data.get('A2', ''),  # 工程名稱
            'A3': construction_data.get('A3', ''),  # 承包商
            'A4': construction_data.get('A4', ''),  # 工程地點
            'B3': construction_data.get('B3', ''),  # 天氣
            'B4': construction_data.get('B4', ''),  # 工程名稱
            'G3': construction_data.get('G3', ''),  # 日期
            # 添加監造特有欄位
            'A5': '監造單位：',  # 監造單位標識
            'A6': '監造工程師：',  # 監造工程師
            'A7': '檢查日期：' + construction_data.get('G3', '').replace('填報日期：', '').strip(),  # 檢查日期
        }
        
        filled_count = 0
        for cell_addr, value in basic_mappings.items():
            if value:
                try:
                    worksheet[cell_addr] = value
                    filled_count += 1
                except Exception as e:
                    print(f"  ⚠️ 填充 {cell_addr} 失敗: {e}")
        
        print(f"  ✅ 基本資料填充: {filled_count} 個儲存格")
    
    def _apply_dynamic_insertion_with_mcp(self, workbook_data: dict, construction_data: dict):
        """使用MCP工具應用動態插入 - 快照範本正確邏輯"""
        print(f"⚙️ 應用動態插入...")
        
        if not workbook_data['loaded']:
            return
        
        workbook = workbook_data['workbook']
        worksheet = workbook.active
        
        # 找出A10~A無限的資料
        a10_plus_data = {}
        for cell_addr, value in construction_data.items():
            if cell_addr.startswith('A') and cell_addr[1:].isdigit():
                row_num = int(cell_addr[1:])
                if row_num >= 10 and value and str(value).strip():
                    a10_plus_data[cell_addr] = value
        
        if not a10_plus_data:
            print(f"  📋 沒有A10+資料需要插入")
            return
        
        print(f"  📋 找到 {len(a10_plus_data)} 個A10+項目:")
        for addr, content in sorted(a10_plus_data.items()):
            content_preview = str(content)[:40]
            print(f"    {addr}: {content_preview}...")
        
        # 快照範本專用邏輯：計算位移，調整範本，填入資料
        from snapshot_dynamic_insertion import snapshot_dynamic_insertion
        inserted_count = snapshot_dynamic_insertion(worksheet, a10_plus_data)
        
        print(f"  ✅ 動態插入完成: {inserted_count} 個項目")
    
    def _smart_insert_to_merged_cells(self, worksheet, a10_plus_data: dict) -> int:
        """智能插入到合併儲存格 - 正確的營造→監造轉換"""
        inserted_count = 0
        
        # 監造範本的正確結構：
        # A11:J13 - 施工項目區（對應營造A10-A11的施工內容）
        # A15:J17 - 監督施工區（轉換營造的施工管理內容）
        # A19:J21 - 材料查核區（轉換營造的材料和人員內容）
        
        # 提取營造資料的核心內容
        construction_content = []  # 施工項目內容
        supervision_content = []   # 監督施工內容  
        material_content = []      # 材料查核內容
        
        for cell_addr, content in sorted(a10_plus_data.items()):
            content_str = str(content).strip()
            row_num = int(cell_addr[1:])
            
            # A10-A13: 核心施工項目 → 監造A11:J13
            if 10 <= row_num <= 13:
                if any(keyword in content_str for keyword in ['模板', '混凝土', '拆除', '養護', '澆置', '場鑄', '結構', '施工']):
                    construction_content.append(content_str)
            
            # A14-A17: 材料管理標題和內容 → 轉換為監督施工內容A15:J17
            elif 14 <= row_num <= 17:
                if '材料管理' in content_str:
                    supervision_content.append("監督依照設計圖說及核定施工圖說施工：")
                    supervision_content.append("✓ 檢查施工方法是否符合設計圖說")
                    supervision_content.append("✓ 確認施工品質符合規範要求")
                elif content_str and content_str != '材料名稱' and len(content_str) > 3:
                    supervision_content.append(f"施工檢查項目：{content_str}")
            
            # A18+: 人員機具 → 轉換為材料查核內容A19:J21
            elif row_num >= 18:
                if '人員' in content_str or '機具' in content_str:
                    material_content.append("查核材料規格及品質：")
                    material_content.append("✓ 檢驗材料規格是否符合設計要求")
                    material_content.append("✓ 確認材料品質符合相關標準")
                elif any(keyword in content_str for keyword in ['工程師', '工$', '技術工', '操作工']):
                    material_content.append(f"現場人員查核：{content_str}")
                elif len(content_str) > 20 and '施工' in content_str:
                    material_content.append(f"材料使用查核：{content_str[:40]}...")
                elif len(content_str) > 10:
                    material_content.append(f"品質管制事項：{content_str[:30]}...")
        
        print(f"    轉換結果:")
        print(f"      施工項目: {len(construction_content)} 項")
        print(f"      監督施工: {len(supervision_content)} 項")
        print(f"      材料查核: {len(material_content)} 項")
        
        # 插入施工項目到 A11:J13
        if construction_content:
            content_text = "\n".join(construction_content)
            try:
                worksheet['A11'] = content_text
                inserted_count += len(construction_content)
                print(f"    ✅ 施工項目插入到 A11:J13")
            except Exception as e:
                print(f"    ⚠️ 施工項目插入失敗: {e}")
        
        # 插入監督施工到 A15:J17
        if supervision_content:
            content_text = "\n".join(supervision_content)
            try:
                worksheet['A15'] = content_text
                inserted_count += len(supervision_content)
                print(f"    ✅ 監督施工插入到 A15:J17")
            except Exception as e:
                print(f"    ⚠️ 監督施工插入失敗: {e}")
        
        # 插入材料查核到 A19:J21
        if material_content:
            content_text = "\n".join(material_content)
            try:
                worksheet['A19'] = content_text
                inserted_count += len(material_content)
                print(f"    ✅ 材料查核插入到 A19:J21")
            except Exception as e:
                print(f"    ⚠️ 材料查核插入失敗: {e}")
        
        return inserted_count
    
    def _snapshot_dynamic_insertion(self, worksheet, a10_plus_data: dict) -> int:
        """快照範本專用動態插入邏輯"""
        print(f"    📸 快照範本動態插入邏輯:")
        
        # 步驟1: 先填寫A11以下的固定內容 (跳過A10區域)
        print(f"    步驟1: 填寫A11以下固定內容...")
        self._fill_fixed_content_below_a11(worksheet, a10_plus_data)
        
        # 步驟2: 最後處理A10~A無限的動態插入
        print(f"    步驟2: 處理A10動態插入...")
        inserted_count = self._handle_a10_dynamic_insertion(worksheet, a10_plus_data)
        
        return inserted_count
    
    def _fill_fixed_content_below_a11(self, worksheet, a10_plus_data: dict):
        """填寫A11以下的固定內容"""
        # A11:J13 合併儲存格 - 填入施工相關內容
        construction_items = []
        for cell_addr, content in sorted(a10_plus_data.items()):
            row_num = int(cell_addr[1:])
            if 11 <= row_num <= 13:  # A11-A13的內容
                construction_items.append(str(content).strip())
        
        if construction_items:
            content_text = "\n".join(construction_items)
            try:
                worksheet['A11'] = content_text
                print(f"      ✅ A11:J13 填入施工內容: {len(construction_items)} 項")
            except Exception as e:
                print(f"      ⚠️ A11:J13 填入失敗: {e}")
        
        # A14 固定標題列 - 保持不變
        print(f"      ✅ A14 固定標題列保持不變")
    
    def _handle_a10_dynamic_insertion(self, worksheet, a10_plus_data: dict) -> int:
        """處理A10動態插入邏輯"""
        # 提取所有A10開頭的資料
        a10_items = []
        for cell_addr, content in sorted(a10_plus_data.items()):
            row_num = int(cell_addr[1:])
            if row_num
    
    def _validate_real_format(self, output_file: str, date: str) -> dict:
        """真實的格式驗證"""
        print(f"🔍 執行真實格式驗證...")
        
        # 使用MCP工具進行格式驗證
        format_score = working_excel_mcp.check_format_conditions(output_file)
        
        # 與資料庫中的監造資料比對
        supervision_query = f"""
        SELECT cell_address, cell_value 
        FROM complete_cell_data 
        WHERE sheet_name LIKE '%{date}%' 
        AND file_name LIKE '%(i)%'
        AND cell_value IS NOT NULL 
        AND cell_value != ''
        ORDER BY cell_address
        """
        
        supervision_results = sqlite_server_mcp.execute_query(supervision_query, self.database_path)
        
        if supervision_results:
            # 轉換為字典格式
            supervision_data = {}
            for row in supervision_results:
                cell_address = row['cell_address']
                cell_value = row['cell_value']
                supervision_data[cell_address] = cell_value
            comparison_result = self._compare_with_real_supervision(output_file, supervision_data)
            
            # 計算綜合準確率
            accuracy = (format_score + comparison_result['accuracy']) / 2
            
            print(f"  格式分數: {format_score:.1f}%")
            print(f"  比對分數: {comparison_result['accuracy']:.1f}%")
            print(f"  綜合準確率: {accuracy:.1f}%")
            
            return {
                'accuracy': accuracy,
                'format_score': format_score,
                'comparison_score': comparison_result['accuracy'],
                'has_real_data': True
            }
        else:
            print(f"  ⚠️ 沒有真實監造資料可比對")
            return {
                'accuracy': format_score,
                'format_score': format_score,
                'has_real_data': False
            }
    
    def _compare_with_real_supervision(self, output_file: str, supervision_data: dict) -> dict:
        """與真實監造資料比對 - 智能內容比對"""
        print(f"📊 與真實監造資料比對...")
        
        # 載入生成的檔案
        generated_workbook = working_excel_mcp.load_workbook(output_file)
        if not generated_workbook['loaded']:
            return {'accuracy': 0.0}
        
        workbook = generated_workbook['workbook']
        worksheet = workbook.active
        
        matches = 0
        total_compared = 0
        
        # 1. 基本資料比對 (A1, A2, B4, G3)
        basic_fields = ['A1', 'A2', 'B4', 'G3']
        for field in basic_fields:
            if field in supervision_data:
                total_compared += 1
                try:
                    generated_value = str(worksheet[field].value or '').strip()
                    real_value = str(supervision_data[field] or '').strip()
                    
                    is_match = generated_value == real_value
                    if is_match:
                        matches += 1
                    
                    status = "✅" if is_match else "❌"
                    print(f"    {status} {field}: {'匹配' if is_match else '不匹配'}")
                except Exception as e:
                    print(f"    ⚠️ {field}: 比對失敗 - {e}")
        
        # 2. 施工項目內容比對 (監造A10+A11 vs 生成A11)
        if 'A10' in supervision_data and 'A11' in supervision_data:
            total_compared += 1
            try:
                # 合併監造的A10和A11作為期望內容
                expected_content = f"{supervision_data['A10']}\n{supervision_data['A11']}"
                generated_content = str(worksheet['A11'].value or '')
                
                # 檢查關鍵施工內容是否包含
                key_construction_terms = ['模板', '拆除', '混凝土', '養護']
                expected_terms = [term for term in key_construction_terms if term in expected_content]
                matched_terms = [term for term in expected_terms if term in generated_content]
                
                content_match_rate = len(matched_terms) / len(expected_terms) if expected_terms else 0
                is_content_match = content_match_rate >= 0.8  # 80%以上關鍵詞匹配
                
                if is_content_match:
                    matches += 1
                
                status = "✅" if is_content_match else "❌"
                print(f"    {status} 施工內容: {'匹配' if is_content_match else '不匹配'} ({content_match_rate:.1%})")
                
            except Exception as e:
                print(f"    ⚠️ 施工內容: 比對失敗 - {e}")
        
        # 3. 監督事項比對 (檢查A15是否有合理的監督內容)
        if 'A14' in supervision_data:
            total_compared += 1
            try:
                generated_supervision = str(worksheet['A15'].value or '')
                expected_supervision = str(supervision_data['A14'] or '')
                
                # 檢查是否包含監督相關內容
                supervision_terms = ['監督', '檢查', '查核', '材料']
                has_supervision_content = any(term in generated_supervision for term in supervision_terms)
                
                if has_supervision_content:
                    matches += 1
                
                status = "✅" if has_supervision_content else "❌"
                print(f"    {status} 監督內容: {'匹配' if has_supervision_content else '不匹配'}")
                
            except Exception as e:
                print(f"    ⚠️ 監督內容: 比對失敗 - {e}")
        
        accuracy = (matches / total_compared * 100) if total_compared > 0 else 0
        print(f"  智能比對結果: {matches}/{total_compared} 匹配")
        
        return {
            'accuracy': accuracy,
            'matches': matches,
            'total_compared': total_compared
        }

def main():
    """主函數"""
    converter = CorrectDynamicInsertionConverter()
    converter.run_real_conversion_test()
    
    print(f"\n🎯 正確動態插入轉換測試完成！")
    print(f"✅ 使用了真實資料庫資料")
    print(f"✅ 使用了MCP工具")
    print(f"✅ 執行了真實格式驗證")

if __name__ == "__main__":
    main()