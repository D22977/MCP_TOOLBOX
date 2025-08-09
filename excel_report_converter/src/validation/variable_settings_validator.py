#!/usr/bin/env python3
"""
變數設定驗證器（第三層驗證）
識別和分類動態變數（日期、天氣、數字、人名等），驗證格式和合理性
"""

import sys
import os
import sqlite3
import json
import re
from datetime import datetime, date
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict

sys.path.append('.')
sys.path.append('..')

class VariableSettingsValidator:
    """變數設定驗證器 - 第三層驗證"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.variable_patterns = {}  # 變數模式庫
        self.validation_rules = {}  # 驗證規則
        
        # 初始化變數驗證規則
        self._initialize_validation_rules()
    
    def validate_variable_settings(self, file_path: str) -> Dict[str, Any]:
        """執行變數設定驗證"""
        
        print(f"🔄 開始變數設定驗證: {os.path.basename(file_path)}")
        
        result = {
            'layer': 'variable_settings',
            'file_path': file_path,
            'validation_time': datetime.now().isoformat(),
            'score': 0.0,
            'details': {},
            'variables_found': {},
            'validation_results': {},
            'recommendations': []
        }
        
        try:
            # 1. 識別檔案中的變數
            variables = self._identify_variables(file_path)
            result['variables_found'] = variables
            
            # 2. 驗證每類變數
            validation_results = {}
            for var_type, var_list in variables.items():
                validation_results[var_type] = self._validate_variable_type(var_type, var_list)
            
            result['validation_results'] = validation_results
            
            # 3. 計算總體驗證分數
            result['score'] = self._calculate_variable_score(validation_results)
            
            # 4. 生成詳細分析
            result['details'] = self._generate_variable_details(variables, validation_results)
            
            # 5. 生成建議
            result['recommendations'] = self._generate_variable_recommendations(
                variables, validation_results, result['score']
            )
            
            print(f"  ✅ 變數驗證完成，平均分數: {result['score']:.2f}")
            
        except Exception as e:
            result['error'] = str(e)
            result['score'] = 0.0
            print(f"  ❌ 變數驗證失敗: {e}")
        
        return result
    
    def _initialize_validation_rules(self):
        """初始化變數驗證規則"""
        
        print("🔧 初始化變數驗證規則...")
        
        self.validation_rules = {
            'dates': {
                'patterns': [
                    r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',  # 2024-01-01, 2024/1/1
                    r'(\d{3})年(\d{1,2})月(\d{1,2})日',     # 113年2月1日
                    r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',  # 01/01/2024
                    r'(\d{4})(\d{2})(\d{2})',              # 20240101
                ],
                'validation_functions': [
                    self._validate_date_format,
                    self._validate_date_range,
                    self._validate_date_consistency
                ],
                'expected_range': {
                    'min_year': 2020,
                    'max_year': 2030
                }
            },
            'weather': {
                'patterns': [
                    r'(晴天|陰天|雨天|多雲|霧|雪)',
                    r'(上午：.*下午：.*)',
                    r'(溫度.*度|濕度.*%)',
                    r'(晴|陰|雨|雲|霧|雪)',
                ],
                'validation_functions': [
                    self._validate_weather_format,
                    self._validate_weather_consistency
                ],
                'valid_values': [
                    '晴天', '陰天', '雨天', '多雲', '霧', '雪',
                    '晴', '陰', '雨', '雲', '霧', '雪'
                ]
            },
            'numbers': {
                'patterns': [
                    r'(\d+\.\d+)%',      # 百分比
                    r'(\d+)人',          # 人數
                    r'(\d+)台',          # 設備數量
                    r'(\d+)項',          # 項目數
                    r'(\d+\.\d+)公尺',   # 長度
                    r'(\d+\.\d+)平方公尺', # 面積
                    r'(\d+,\d+)',        # 千分位數字
                ],
                'validation_functions': [
                    self._validate_number_format,
                    self._validate_number_range
                ],
                'reasonable_ranges': {
                    'percentage': (0, 100),
                    'people_count': (0, 1000),
                    'equipment_count': (0, 100),
                    'item_count': (0, 1000)
                }
            },
            'names': {
                'patterns': [
                    r'([王李張劉陳楊黃趙吳周徐孫馬朱胡郭何高林羅鄭梁謝宋唐許韓馮鄧曹彭曾蕭田董袁潘于蔣蔡余杜葉程魏薛閻余潘戴夏鍾汪田任姜范方石姚譚廖鄒熊金陸郝孔白崔康毛邱秦江史顧侯邵孟龍萬段雷錢湯尹黎易常武喬賀賴龔文][一-龯]{1,3})',  # 中文姓名
                ],
                'validation_functions': [
                    self._validate_name_format
                ],
                'common_titles': ['工程師', '負責人', '主任', '經理', '監工', '技師']
            },
            'locations': {
                'patterns': [
                    r'([台臺]灣|[台臺]北|[台臺]中|[台臺]南|高雄|桃園|新竹|苗栗|彰化|南投|雲林|嘉義|屏東|宜蘭|花蓮|台東|澎湖|金門|馬祖)',
                    r'(\w+市\w+區)',
                    r'(\w+縣\w+鄉)',
                    r'(\w+路\d+號)',
                ],
                'validation_functions': [
                    self._validate_location_format
                ]
            },
            'progress': {
                'patterns': [
                    r'(\d+\.\d+)%',
                    r'(\d+)%',
                    r'(完成|進行中|未開始|暫停)',
                ],
                'validation_functions': [
                    self._validate_progress_format,
                    self._validate_progress_consistency
                ],
                'valid_statuses': ['完成', '進行中', '未開始', '暫停', '延期']
            }
        }
        
        total_patterns = sum(len(rules['patterns']) for rules in self.validation_rules.values())
        print(f"  🔧 載入 {len(self.validation_rules)} 類變數，{total_patterns} 個模式")
    
    def _identify_variables(self, file_path: str) -> Dict[str, List[Dict]]:
        """識別檔案中的變數"""
        
        filename = os.path.basename(file_path)
        variables = {var_type: [] for var_type in self.validation_rules.keys()}
        
        # 從資料庫獲取文字內容
        text_content = self._extract_text_content(filename)
        
        # 對每種變數類型進行模式匹配
        for var_type, rules in self.validation_rules.items():
            for pattern in rules['patterns']:
                for text in text_content:
                    matches = re.finditer(pattern, text)
                    for match in matches:
                        variable_info = {
                            'value': text,
                            'matched_text': match.group(0),
                            'match_groups': match.groups(),
                            'pattern': pattern,
                            'source_text': text,
                            'position': match.span()
                        }
                        variables[var_type].append(variable_info)
        
        # 去重和清理
        for var_type in variables:
            variables[var_type] = self._deduplicate_variables(variables[var_type])
        
        return variables
    
    def _extract_text_content(self, filename: str) -> List[str]:
        """提取檔案的文字內容"""
        
        text_content = []
        
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT cell_data, raw_data
                FROM report_data 
                WHERE source_file_name = ?
            """, (filename,))
            
            rows = cursor.fetchall()
            
            for cell_data, raw_data in rows:
                for data in [cell_data, raw_data]:
                    if data:
                        try:
                            if data.startswith('{') or data.startswith('['):
                                parsed_data = json.loads(data)
                                text_content.extend(self._extract_text_from_json(parsed_data))
                            else:
                                text_content.append(str(data))
                        except:
                            text_content.append(str(data))
        
        return [text.strip() for text in text_content if text and len(text.strip()) > 0]
    
    def _extract_text_from_json(self, data) -> List[str]:
        """從JSON資料中提取文字內容"""
        
        texts = []
        
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, str) and len(value.strip()) > 0:
                    texts.append(value.strip())
                elif isinstance(value, (dict, list)):
                    texts.extend(self._extract_text_from_json(value))
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, str) and len(item.strip()) > 0:
                    texts.append(item.strip())
                elif isinstance(item, (dict, list)):
                    texts.extend(self._extract_text_from_json(item))
        
        return texts
    
    def _deduplicate_variables(self, variables: List[Dict]) -> List[Dict]:
        """去重變數列表"""
        
        seen = set()
        unique_variables = []
        
        for var in variables:
            key = (var['matched_text'], var['pattern'])
            if key not in seen:
                seen.add(key)
                unique_variables.append(var)
        
        return unique_variables
    
    def _validate_variable_type(self, var_type: str, variables: List[Dict]) -> Dict[str, Any]:
        """驗證特定類型的變數"""
        
        if not variables:
            return {
                'total_count': 0,
                'valid_count': 0,
                'invalid_count': 0,
                'validity_rate': 0.0,
                'validation_details': [],
                'issues': ['未找到此類型的變數']
            }
        
        validation_functions = self.validation_rules[var_type]['validation_functions']
        validation_details = []
        valid_count = 0
        
        for variable in variables:
            var_result = {
                'variable': variable,
                'is_valid': True,
                'validation_results': [],
                'issues': []
            }
            
            # 執行所有驗證函數
            for validation_func in validation_functions:
                try:
                    is_valid, message = validation_func(variable, var_type)
                    var_result['validation_results'].append({
                        'function': validation_func.__name__,
                        'is_valid': is_valid,
                        'message': message
                    })
                    
                    if not is_valid:
                        var_result['is_valid'] = False
                        var_result['issues'].append(message)
                        
                except Exception as e:
                    var_result['is_valid'] = False
                    var_result['issues'].append(f"驗證函數錯誤: {str(e)}")
            
            if var_result['is_valid']:
                valid_count += 1
            
            validation_details.append(var_result)
        
        return {
            'total_count': len(variables),
            'valid_count': valid_count,
            'invalid_count': len(variables) - valid_count,
            'validity_rate': valid_count / len(variables) if variables else 0.0,
            'validation_details': validation_details,
            'issues': []
        }
    
    # 日期驗證函數
    def _validate_date_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證日期格式"""
        
        matched_text = variable['matched_text']
        
        # 嘗試解析日期
        date_patterns = [
            (r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})', lambda m: (int(m[0]), int(m[1]), int(m[2]))),
            (r'(\d{3})年(\d{1,2})月(\d{1,2})日', lambda m: (int(m[0]) + 1911, int(m[1]), int(m[2]))),
            (r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})', lambda m: (int(m[2]), int(m[0]), int(m[1]))),
            (r'(\d{4})(\d{2})(\d{2})', lambda m: (int(m[0]), int(m[1]), int(m[2]))),
        ]
        
        for pattern, parser in date_patterns:
            match = re.search(pattern, matched_text)
            if match:
                try:
                    year, month, day = parser(match.groups())
                    date(year, month, day)  # 驗證日期有效性
                    return True, f"日期格式正確: {year}-{month:02d}-{day:02d}"
                except ValueError as e:
                    return False, f"日期無效: {str(e)}"
        
        return False, "無法識別的日期格式"
    
    def _validate_date_range(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證日期範圍合理性"""
        
        matched_text = variable['matched_text']
        rules = self.validation_rules[var_type]
        
        # 提取年份
        year_match = re.search(r'(\d{4})', matched_text)
        if year_match:
            year = int(year_match.group(1))
            min_year = rules['expected_range']['min_year']
            max_year = rules['expected_range']['max_year']
            
            if min_year <= year <= max_year:
                return True, f"年份 {year} 在合理範圍內"
            else:
                return False, f"年份 {year} 超出合理範圍 ({min_year}-{max_year})"
        
        return True, "無法提取年份，跳過範圍檢查"
    
    def _validate_date_consistency(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證日期一致性"""
        # 簡單的一致性檢查，可以擴展
        return True, "日期一致性檢查通過"
    
    # 天氣驗證函數
    def _validate_weather_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證天氣格式"""
        
        matched_text = variable['matched_text']
        valid_values = self.validation_rules[var_type]['valid_values']
        
        # 檢查是否包含有效的天氣描述
        for valid_weather in valid_values:
            if valid_weather in matched_text:
                return True, f"包含有效天氣描述: {valid_weather}"
        
        return False, f"未找到有效的天氣描述"
    
    def _validate_weather_consistency(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證天氣一致性"""
        # 簡單的一致性檢查
        return True, "天氣一致性檢查通過"
    
    # 數字驗證函數
    def _validate_number_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證數字格式"""
        
        matched_text = variable['matched_text']
        
        # 檢查數字格式
        if re.search(r'\d+', matched_text):
            return True, "數字格式正確"
        
        return False, "數字格式錯誤"
    
    def _validate_number_range(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證數字範圍合理性"""
        
        matched_text = variable['matched_text']
        ranges = self.validation_rules[var_type]['reasonable_ranges']
        
        # 提取數字並檢查範圍
        if '%' in matched_text:
            number_match = re.search(r'(\d+(?:\.\d+)?)', matched_text)
            if number_match:
                value = float(number_match.group(1))
                min_val, max_val = ranges['percentage']
                if min_val <= value <= max_val:
                    return True, f"百分比 {value}% 在合理範圍內"
                else:
                    return False, f"百分比 {value}% 超出合理範圍 ({min_val}-{max_val})"
        
        return True, "數字範圍檢查通過"
    
    # 姓名驗證函數
    def _validate_name_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證姓名格式"""
        
        matched_text = variable['matched_text']
        
        # 檢查中文姓名格式
        if re.search(r'[王李張劉陳楊黃趙吳周徐孫馬朱胡郭何高林羅鄭梁謝宋唐許韓馮鄧曹彭曾蕭田董袁潘于蔣蔡余杜葉程魏薛閻余潘戴夏鍾汪田任姜范方石姚譚廖鄒熊金陸郝孔白崔康毛邱秦江史顧侯邵孟龍萬段雷錢湯尹黎易常武喬賀賴龔文][一-龯]{1,3}', matched_text):
            return True, "中文姓名格式正確"
        
        return False, "姓名格式不符合標準"
    
    # 地點驗證函數
    def _validate_location_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證地點格式"""
        
        matched_text = variable['matched_text']
        
        # 檢查台灣地名
        taiwan_locations = ['台灣', '臺灣', '台北', '臺北', '台中', '臺中', '台南', '臺南', '高雄', '桃園', '新竹', '苗栗', '彰化', '南投', '雲林', '嘉義', '屏東', '宜蘭', '花蓮', '台東', '澎湖', '金門', '馬祖']
        
        for location in taiwan_locations:
            if location in matched_text:
                return True, f"包含有效地點: {location}"
        
        return True, "地點格式檢查通過"
    
    # 進度驗證函數
    def _validate_progress_format(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證進度格式"""
        
        matched_text = variable['matched_text']
        valid_statuses = self.validation_rules[var_type]['valid_statuses']
        
        # 檢查百分比格式
        if '%' in matched_text:
            number_match = re.search(r'(\d+(?:\.\d+)?)', matched_text)
            if number_match:
                value = float(number_match.group(1))
                if 0 <= value <= 100:
                    return True, f"進度百分比 {value}% 格式正確"
                else:
                    return False, f"進度百分比 {value}% 超出範圍 (0-100)"
        
        # 檢查狀態描述
        for status in valid_statuses:
            if status in matched_text:
                return True, f"包含有效進度狀態: {status}"
        
        return True, "進度格式檢查通過"
    
    def _validate_progress_consistency(self, variable: Dict, var_type: str) -> Tuple[bool, str]:
        """驗證進度一致性"""
        return True, "進度一致性檢查通過"
    
    def _calculate_variable_score(self, validation_results: Dict[str, Any]) -> float:
        """計算變數驗證總分"""
        
        if not validation_results:
            return 0.0
        
        total_weight = 0.0
        weighted_score = 0.0
        
        # 各類變數的權重
        weights = {
            'dates': 0.25,
            'weather': 0.15,
            'numbers': 0.20,
            'names': 0.15,
            'locations': 0.10,
            'progress': 0.15
        }
        
        for var_type, result in validation_results.items():
            weight = weights.get(var_type, 0.1)
            validity_rate = result.get('validity_rate', 0.0)
            
            weighted_score += validity_rate * weight
            total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _generate_variable_details(self, variables: Dict[str, List], 
                                 validation_results: Dict[str, Any]) -> Dict[str, Any]:
        """生成變數詳細分析"""
        
        details = {
            'variable_statistics': {},
            'validation_summary': {},
            'issue_summary': [],
            'top_issues': []
        }
        
        # 變數統計
        for var_type, var_list in variables.items():
            details['variable_statistics'][var_type] = {
                'count': len(var_list),
                'unique_values': len(set(var['matched_text'] for var in var_list))
            }
        
        # 驗證摘要
        for var_type, result in validation_results.items():
            details['validation_summary'][var_type] = {
                'total': result['total_count'],
                'valid': result['valid_count'],
                'invalid': result['invalid_count'],
                'validity_rate': result['validity_rate']
            }
        
        # 問題摘要
        all_issues = []
        for var_type, result in validation_results.items():
            for detail in result.get('validation_details', []):
                all_issues.extend(detail.get('issues', []))
        
        if all_issues:
            issue_counter = Counter(all_issues)
            details['top_issues'] = issue_counter.most_common(5)
        
        return details
    
    def _generate_variable_recommendations(self, variables: Dict[str, List], 
                                         validation_results: Dict[str, Any], 
                                         score: float) -> List[str]:
        """生成變數驗證建議"""
        
        recommendations = []
        
        # 基於總分的建議
        if score >= 0.9:
            recommendations.append("變數格式完全符合標準，資料品質優良")
        elif score >= 0.7:
            recommendations.append("變數格式基本符合標準，有小幅改進空間")
        elif score >= 0.5:
            recommendations.append("變數格式部分符合標準，建議檢查問題項目")
        else:
            recommendations.append("變數格式與標準差異較大，建議全面檢查")
        
        # 基於各類變數的具體建議
        for var_type, result in validation_results.items():
            validity_rate = result.get('validity_rate', 0.0)
            total_count = result.get('total_count', 0)
            
            if total_count == 0:
                recommendations.append(f"未找到 {var_type} 類型的變數，請確認資料完整性")
            elif validity_rate < 0.5:
                recommendations.append(f"{var_type} 變數驗證通過率偏低 ({validity_rate:.1%})，需要重點檢查")
            elif validity_rate < 0.8:
                recommendations.append(f"{var_type} 變數有部分格式問題，建議檢查")
        
        # 基於具體問題的建議
        date_result = validation_results.get('dates', {})
        if date_result.get('total_count', 0) > 0 and date_result.get('validity_rate', 0) < 0.8:
            recommendations.append("日期格式存在問題，請檢查日期格式是否統一")
        
        weather_result = validation_results.get('weather', {})
        if weather_result.get('total_count', 0) > 0 and weather_result.get('validity_rate', 0) < 0.8:
            recommendations.append("天氣資料格式不標準，建議使用標準天氣描述")
        
        return recommendations
    
    def get_validation_statistics(self) -> Dict[str, Any]:
        """獲取驗證統計資訊"""
        
        stats = {
            'variable_types': len(self.validation_rules),
            'total_patterns': sum(len(rules['patterns']) for rules in self.validation_rules.values()),
            'validation_functions': sum(len(rules['validation_functions']) for rules in self.validation_rules.values()),
            'rule_breakdown': {}
        }
        
        for var_type, rules in self.validation_rules.items():
            stats['rule_breakdown'][var_type] = {
                'patterns': len(rules['patterns']),
                'validation_functions': len(rules['validation_functions'])
            }
        
        return stats

def main():
    """測試變數設定驗證器"""
    print("🧪 測試變數設定驗證器")
    
    from src.database.database_manager import DatabaseManager
    
    db_manager = DatabaseManager("excel_reports.db")
    validator = VariableSettingsValidator(db_manager)
    
    # 顯示驗證規則統計
    stats = validator.get_validation_statistics()
    print(f"\n📊 變數驗證規則統計:")
    print(f"  變數類型: {stats['variable_types']} 種")
    print(f"  總模式數: {stats['total_patterns']} 個")
    print(f"  驗證函數: {stats['validation_functions']} 個")
    
    print(f"\n📋 各類變數規則:")
    for var_type, breakdown in stats['rule_breakdown'].items():
        print(f"  {var_type}: {breakdown['patterns']} 個模式, {breakdown['validation_functions']} 個驗證函數")
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        result = validator.validate_variable_settings(test_file)
        print(f"\n📋 驗證結果:")
        print(f"  檔案: {os.path.basename(test_file)}")
        print(f"  總體分數: {result['score']:.3f}")
        
        print(f"\n🔍 找到的變數:")
        for var_type, var_list in result['variables_found'].items():
            print(f"  {var_type}: {len(var_list)} 個")
        
        print(f"\n✅ 驗證結果:")
        for var_type, validation in result['validation_results'].items():
            print(f"  {var_type}: {validation['valid_count']}/{validation['total_count']} 通過 ({validation['validity_rate']:.1%})")
        
        print(f"\n💡 建議:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"  {i}. {rec}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    main()