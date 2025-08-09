#!/usr/bin/env python3
"""
資料提取器
從營造日報Excel檔案提取結構化資料
"""

import pandas as pd
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from .data_models import ConstructionData, DataExtractionError

class DataExtractor:
    """資料提取器"""
    
    def __init__(self):
        self.extraction_rules = self._load_extraction_rules()
        print("📊 資料提取器已初始化")
    
    def _load_extraction_rules(self) -> Dict[str, Any]:
        """載入資料提取規則"""
        
        return {
            'project_patterns': [
                r'工程名稱[：:]\s*(.+)',
                r'專案名稱[：:]\s*(.+)',
                r'Project[：:]\s*(.+)'
            ],
            'contractor_patterns': [
                r'承攬廠商[：:]\s*(.+)',
                r'營造廠商[：:]\s*(.+)',
                r'施工廠商[：:]\s*(.+)'
            ],
            'date_patterns': [
                r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',
                r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',
                r'民國(\d{2,3})年(\d{1,2})月(\d{1,2})日'
            ],
            'location_patterns': [
                r'工程地點[：:]\s*(.+)',
                r'施工地點[：:]\s*(.+)',
                r'地點[：:]\s*(.+)'
            ],
            'progress_patterns': [
                r'進度[：:]\s*(.+)',
                r'完成度[：:]\s*(.+)',
                r'(\d+\.?\d*)%'
            ]
        }
    
    def extract_construction_data(self, excel_file: str) -> ConstructionData:
        """從Excel檔案提取營造資料"""
        
        print(f"  📂 讀取檔案: {Path(excel_file).name}")
        
        try:
            # 讀取所有工作表
            excel_data = pd.read_excel(excel_file, sheet_name=None)
            
            # 合併所有工作表的資料
            all_text_data = self._extract_all_text(excel_data)
            
            # 提取結構化資料
            construction_data = ConstructionData()
            
            # 基本資訊提取
            construction_data.project_name = self._extract_project_name(all_text_data)
            construction_data.contractor_name = self._extract_contractor_name(all_text_data)
            construction_data.report_date = self._extract_report_date(all_text_data, excel_file)
            construction_data.project_location = self._extract_project_location(all_text_data)
            
            # 內容提取
            construction_data.construction_content = self._extract_construction_content(all_text_data)
            construction_data.construction_progress = self._extract_construction_progress(all_text_data)
            
            # 詳細資訊提取
            construction_data.materials_used = self._extract_materials(all_text_data)
            construction_data.equipment_used = self._extract_equipment(all_text_data)
            construction_data.quality_checks = self._extract_quality_checks(all_text_data)
            construction_data.safety_measures = self._extract_safety_measures(all_text_data)
            construction_data.issues_found = self._extract_issues(all_text_data)
            construction_data.weather_conditions = self._extract_weather(all_text_data)
            
            # 人員數量提取
            construction_data.personnel_count = self._extract_personnel_count(all_text_data)
            
            # 儲存原始資料
            construction_data.raw_data = {
                'excel_file': excel_file,
                'sheets': list(excel_data.keys()),
                'extraction_timestamp': datetime.now().isoformat()
            }
            
            print(f"    ✅ 資料提取完成")
            print(f"    📋 專案: {construction_data.project_name[:30]}...")
            print(f"    🏢 廠商: {construction_data.contractor_name[:20]}...")
            print(f"    📅 日期: {construction_data.report_date}")
            
            return construction_data
            
        except Exception as e:
            raise DataExtractionError(f"資料提取失敗: {str(e)}", "EXTRACTION_FAILED", 
                                    {"file": excel_file, "error": str(e)})
    
    def _extract_all_text(self, excel_data: Dict[str, pd.DataFrame]) -> str:
        """提取所有工作表的文字內容"""
        
        all_text = []
        
        for sheet_name, df in excel_data.items():
            # 將DataFrame轉換為文字
            for _, row in df.iterrows():
                for cell_value in row:
                    if pd.notna(cell_value):
                        cell_str = str(cell_value).strip()
                        if cell_str and len(cell_str) > 1:
                            all_text.append(cell_str)
        
        return '\n'.join(all_text)
    
    def _extract_project_name(self, text_data: str) -> str:
        """提取工程名稱"""
        
        for pattern in self.extraction_rules['project_patterns']:
            match = re.search(pattern, text_data, re.IGNORECASE)
            if match:
                project_name = match.group(1).strip()
                # 清理常見的後綴
                project_name = re.sub(r'_write\.xlsx?$', '', project_name)
                return project_name
        
        # 如果沒有找到，嘗試從常見位置提取
        lines = text_data.split('\n')
        for line in lines[:10]:  # 檢查前10行
            if '工程' in line and len(line) > 5 and len(line) < 100:
                return line.strip()
        
        return "未知工程"
    
    def _extract_contractor_name(self, text_data: str) -> str:
        """提取承攬廠商名稱"""
        
        for pattern in self.extraction_rules['contractor_patterns']:
            match = re.search(pattern, text_data, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # 尋找包含"公司"、"營造"、"工程"的行
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in ['公司', '營造', '承攬']) and len(line) < 50:
                return line.strip()
        
        return "未知廠商"
    
    def _extract_report_date(self, text_data: str, file_path: str) -> str:
        """提取報表日期"""
        
        # 首先嘗試從檔案名稱提取日期
        file_name = Path(file_path).name
        
        # 檔案名稱中的日期模式
        file_date_patterns = [
            r'(\d{4})-(\d{2})-(\d{2})',
            r'(\d{4})(\d{2})(\d{2})',
            r'(\d{2})(\d{2})(\d{2})'
        ]
        
        for pattern in file_date_patterns:
            match = re.search(pattern, file_name)
            if match:
                if len(match.group(1)) == 4:  # YYYY format
                    return f"{match.group(1)}/{match.group(2)}/{match.group(3)}"
                else:  # YY format, assume 20XX
                    year = int(match.group(1))
                    if year < 50:
                        year += 2000
                    else:
                        year += 1900
                    return f"{year}/{match.group(2)}/{match.group(3)}"
        
        # 從內容中提取日期
        for pattern in self.extraction_rules['date_patterns']:
            match = re.search(pattern, text_data)
            if match:
                if '民國' in pattern:
                    # 民國年轉西元年
                    roc_year = int(match.group(1))
                    ad_year = roc_year + 1911
                    return f"{ad_year}/{match.group(2).zfill(2)}/{match.group(3).zfill(2)}"
                else:
                    groups = match.groups()
                    if len(groups[0]) == 4:  # YYYY format
                        return f"{groups[0]}/{groups[1].zfill(2)}/{groups[2].zfill(2)}"
                    else:  # MM/DD/YYYY or DD/MM/YYYY
                        return f"{groups[2]}/{groups[0].zfill(2)}/{groups[1].zfill(2)}"
        
        return datetime.now().strftime("%Y/%m/%d")
    
    def _extract_project_location(self, text_data: str) -> str:
        """提取工程地點"""
        
        for pattern in self.extraction_rules['location_patterns']:
            match = re.search(pattern, text_data, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # 尋找包含地名的行
        location_keywords = ['縣', '市', '區', '鄉', '鎮', '村', '路', '街', '號']
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in location_keywords) and len(line) < 100:
                return line.strip()
        
        return "未指定地點"
    
    def _extract_construction_content(self, text_data: str) -> str:
        """提取施工內容"""
        
        content_keywords = ['施工', '澆置', '安裝', '組立', '焊接', '檢驗', '測試']
        content_lines = []
        
        lines = text_data.split('\n')
        for line in lines:
            line = line.strip()
            if any(keyword in line for keyword in content_keywords) and len(line) > 5:
                content_lines.append(line)
        
        # 取前5行最相關的內容
        return '\n'.join(content_lines[:5]) if content_lines else "施工內容待確認"
    
    def _extract_construction_progress(self, text_data: str) -> str:
        """提取施工進度"""
        
        for pattern in self.extraction_rules['progress_patterns']:
            match = re.search(pattern, text_data, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "進度待確認"
    
    def _extract_materials(self, text_data: str) -> List[str]:
        """提取使用材料"""
        
        material_keywords = ['混凝土', '鋼筋', '水泥', '砂石', '磚塊', '鋼材', '木材']
        materials = []
        
        lines = text_data.split('\n')
        for line in lines:
            for keyword in material_keywords:
                if keyword in line and keyword not in materials:
                    materials.append(keyword)
        
        return materials
    
    def _extract_equipment(self, text_data: str) -> List[str]:
        """提取使用設備"""
        
        equipment_keywords = ['起重機', '挖土機', '混凝土泵車', '鷹架', '模板', '電焊機']
        equipment = []
        
        lines = text_data.split('\n')
        for line in lines:
            for keyword in equipment_keywords:
                if keyword in line and keyword not in equipment:
                    equipment.append(keyword)
        
        return equipment
    
    def _extract_quality_checks(self, text_data: str) -> List[str]:
        """提取品質檢查項目"""
        
        quality_keywords = ['檢查', '檢驗', '測試', '確認', '驗收']
        quality_checks = []
        
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in quality_keywords) and '品質' in line:
                quality_checks.append(line.strip())
        
        return quality_checks[:3]  # 限制數量
    
    def _extract_safety_measures(self, text_data: str) -> List[str]:
        """提取安全措施"""
        
        safety_keywords = ['安全', '防護', '警示', '圍籬', '安全帽', '安全帶']
        safety_measures = []
        
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in safety_keywords):
                safety_measures.append(line.strip())
        
        return safety_measures[:3]  # 限制數量
    
    def _extract_issues(self, text_data: str) -> List[str]:
        """提取發現問題"""
        
        issue_keywords = ['問題', '缺失', '異常', '不符', '改善', '注意']
        issues = []
        
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in issue_keywords):
                issues.append(line.strip())
        
        return issues[:3]  # 限制數量
    
    def _extract_weather(self, text_data: str) -> str:
        """提取天氣狀況"""
        
        weather_keywords = ['晴', '陰', '雨', '多雲', '颱風', '天氣']
        
        lines = text_data.split('\n')
        for line in lines:
            if any(keyword in line for keyword in weather_keywords):
                return line.strip()
        
        return "天氣狀況未記錄"
    
    def _extract_personnel_count(self, text_data: str) -> int:
        """提取人員數量"""
        
        # 尋找人員數量的模式
        personnel_patterns = [
            r'人員[：:]?\s*(\d+)\s*人',
            r'工人[：:]?\s*(\d+)\s*人',
            r'(\d+)\s*名工人'
        ]
        
        for pattern in personnel_patterns:
            match = re.search(pattern, text_data, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 0

def main():
    """主函數 - 測試資料提取"""
    
    print("🚀 資料提取器測試")
    print("=" * 40)
    
    extractor = DataExtractor()
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        try:
            data = extractor.extract_construction_data(test_file)
            
            print(f"\\n📊 提取結果:")
            print(f"  工程名稱: {data.project_name}")
            print(f"  承攬廠商: {data.contractor_name}")
            print(f"  報表日期: {data.report_date}")
            print(f"  工程地點: {data.project_location}")
            print(f"  施工內容: {data.construction_content[:50]}...")
            print(f"  使用材料: {data.materials_used}")
            print(f"  人員數量: {data.personnel_count}")
            
        except Exception as e:
            print(f"❌ 測試失敗: {e}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    import os
    main()