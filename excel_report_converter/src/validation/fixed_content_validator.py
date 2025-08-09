#!/usr/bin/env python3
"""
固定內容驗證器（第二層驗證）
識別多個檔案中重複出現的固定文字內容，建立標準用語和標題的模式庫
"""

import sys
import os
import sqlite3
import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict

sys.path.append('.')
sys.path.append('..')

class FixedContentValidator:
    """固定內容驗證器 - 第二層驗證"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.fixed_patterns = {}  # 固定內容模式庫
        self.standard_phrases = {}  # 標準用語庫
        
        # 初始化時載入固定內容模式
        self._load_fixed_content_patterns()
    
    def validate_fixed_content(self, file_path: str) -> Dict[str, Any]:
        """執行固定內容驗證"""
        
        print(f"📝 開始固定內容驗證: {os.path.basename(file_path)}")
        
        result = {
            'layer': 'fixed_content',
            'file_path': file_path,
            'validation_time': datetime.now().isoformat(),
            'score': 0.0,
            'details': {},
            'matched_patterns': [],
            'missing_patterns': [],
            'recommendations': []
        }
        
        try:
            # 1. 提取當前檔案的文字內容
            text_content = self._extract_text_content(file_path)
            result['details']['extracted_text_count'] = len(text_content)
            
            # 2. 檢查固定內容模式匹配
            pattern_matches = self._check_pattern_matches(text_content)
            result['matched_patterns'] = pattern_matches['matched']
            result['missing_patterns'] = pattern_matches['missing']
            
            # 3. 計算匹配分數
            result['score'] = self._calculate_content_score(pattern_matches)
            
            # 4. 生成詳細分析
            result['details'].update(self._generate_content_details(text_content, pattern_matches))
            
            # 5. 生成建議
            result['recommendations'] = self._generate_content_recommendations(
                pattern_matches, result['score']
            )
            
            print(f"  ✅ 固定內容驗證完成，匹配率: {result['score']:.2f}")
            
        except Exception as e:
            result['error'] = str(e)
            result['score'] = 0.0
            print(f"  ❌ 固定內容驗證失敗: {e}")
        
        return result
    
    def _load_fixed_content_patterns(self):
        """載入固定內容模式庫"""
        
        print("📋 載入固定內容模式庫...")
        
        # 基於營造和監造報表的標準固定內容
        self.fixed_patterns = {
            'report_titles': {
                'construction': [
                    {'pattern': '建築物施工日誌', 'weight': 1.0, 'type': 'primary_title'},
                    {'pattern': '施工日誌', 'weight': 0.8, 'type': 'secondary_title'},
                    {'pattern': '營造日報', 'weight': 0.7, 'type': 'report_type'}
                ],
                'supervision': [
                    {'pattern': '公共工程監造報表', 'weight': 1.0, 'type': 'primary_title'},
                    {'pattern': '監造報表', 'weight': 0.8, 'type': 'secondary_title'},
                    {'pattern': '監造日報', 'weight': 0.7, 'type': 'report_type'}
                ]
            },
            'field_labels': {
                'basic_info': [
                    {'pattern': '工程名稱', 'weight': 0.9, 'type': 'field_label'},
                    {'pattern': '填報日期', 'weight': 0.9, 'type': 'field_label'},
                    {'pattern': '本日天氣', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '天氣', 'weight': 0.7, 'type': 'field_label'},
                    {'pattern': '契約工期', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '開工日期', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '完工日期', 'weight': 0.8, 'type': 'field_label'}
                ],
                'construction_specific': [
                    {'pattern': '承攬廠商名稱', 'weight': 0.9, 'type': 'field_label'},
                    {'pattern': '工地負責人', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '監工簽名', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '施工項目', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '施工內容', 'weight': 0.8, 'type': 'field_label'}
                ],
                'supervision_specific': [
                    {'pattern': '監造單位', 'weight': 0.9, 'type': 'field_label'},
                    {'pattern': '監造工程師', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '監造簽名', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '監造項目', 'weight': 0.8, 'type': 'field_label'},
                    {'pattern': '監造內容', 'weight': 0.8, 'type': 'field_label'}
                ]
            },
            'section_headers': {
                'common': [
                    {'pattern': '品質管制', 'weight': 0.8, 'type': 'section_header'},
                    {'pattern': '安全管制', 'weight': 0.8, 'type': 'section_header'},
                    {'pattern': '環境保護', 'weight': 0.7, 'type': 'section_header'},
                    {'pattern': '特殊事項', 'weight': 0.7, 'type': 'section_header'},
                    {'pattern': '備註', 'weight': 0.6, 'type': 'section_header'}
                ],
                'construction': [
                    {'pattern': '施工計畫', 'weight': 0.8, 'type': 'section_header'},
                    {'pattern': '材料管制', 'weight': 0.7, 'type': 'section_header'},
                    {'pattern': '機具管制', 'weight': 0.7, 'type': 'section_header'}
                ],
                'supervision': [
                    {'pattern': '監造意見', 'weight': 0.8, 'type': 'section_header'},
                    {'pattern': '改善建議', 'weight': 0.7, 'type': 'section_header'},
                    {'pattern': '後續追蹤', 'weight': 0.7, 'type': 'section_header'}
                ]
            },
            'standard_phrases': {
                'compliance': [
                    {'pattern': '依施工計畫書執行', 'weight': 0.8, 'type': 'standard_phrase'},
                    {'pattern': '符合規範要求', 'weight': 0.7, 'type': 'standard_phrase'},
                    {'pattern': '品質良好', 'weight': 0.6, 'type': 'standard_phrase'},
                    {'pattern': '施工正常', 'weight': 0.6, 'type': 'standard_phrase'}
                ],
                'issues': [
                    {'pattern': '需改善', 'weight': 0.7, 'type': 'standard_phrase'},
                    {'pattern': '待確認', 'weight': 0.6, 'type': 'standard_phrase'},
                    {'pattern': '持續追蹤', 'weight': 0.6, 'type': 'standard_phrase'}
                ]
            }
        }
        
        # 統計模式數量
        total_patterns = 0
        for category in self.fixed_patterns.values():
            if isinstance(category, dict):
                for subcategory in category.values():
                    total_patterns += len(subcategory)
            else:
                total_patterns += len(category)
        
        print(f"  📊 載入 {total_patterns} 個固定內容模式")
        
        # 從資料庫學習額外的固定內容
        self._learn_patterns_from_database()
    
    def _learn_patterns_from_database(self):
        """從資料庫學習額外的固定內容模式"""
        
        try:
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # 從report_data表提取常見的文字內容
                cursor.execute("""
                    SELECT cell_data, report_type, COUNT(*) as frequency
                    FROM report_data 
                    WHERE cell_data IS NOT NULL 
                    AND LENGTH(cell_data) > 10
                    GROUP BY cell_data, report_type
                    HAVING frequency > 1
                    ORDER BY frequency DESC
                    LIMIT 50
                """)
                
                common_content = cursor.fetchall()
                
                # 分析常見內容，提取可能的固定模式
                learned_patterns = []
                
                for content, report_type, frequency in common_content:
                    try:
                        # 解析JSON內容
                        if content.startswith('{') or content.startswith('['):
                            data = json.loads(content)
                            # 從JSON中提取文字內容
                            text_values = self._extract_text_from_json(data)
                            
                            for text in text_values:
                                if self._is_likely_fixed_content(text):
                                    learned_patterns.append({
                                        'pattern': text,
                                        'weight': min(0.5 + frequency * 0.1, 0.9),
                                        'type': 'learned_pattern',
                                        'source': report_type,
                                        'frequency': frequency
                                    })
                    except:
                        continue
                
                # 添加學習到的模式
                if learned_patterns:
                    if 'learned' not in self.fixed_patterns:
                        self.fixed_patterns['learned'] = {}
                    self.fixed_patterns['learned']['database_patterns'] = learned_patterns[:20]  # 限制數量
                    
                    print(f"  🧠 從資料庫學習到 {len(learned_patterns[:20])} 個額外模式")
                
        except Exception as e:
            print(f"  ⚠️ 從資料庫學習模式失敗: {e}")
    
    def _extract_text_from_json(self, data) -> List[str]:
        """從JSON資料中提取文字內容"""
        
        texts = []
        
        if isinstance(data, dict):
            for value in data.values():
                if isinstance(value, str) and len(value.strip()) > 2:
                    texts.append(value.strip())
                elif isinstance(value, (dict, list)):
                    texts.extend(self._extract_text_from_json(value))
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, str) and len(item.strip()) > 2:
                    texts.append(item.strip())
                elif isinstance(item, (dict, list)):
                    texts.extend(self._extract_text_from_json(item))
        
        return texts
    
    def _is_likely_fixed_content(self, text: str) -> bool:
        """判斷文字是否可能是固定內容"""
        
        # 過濾條件
        if len(text) < 3 or len(text) > 50:
            return False
        
        # 包含數字或日期的通常是動態內容
        if re.search(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', text):  # 日期格式
            return False
        
        if re.search(r'\d+\.\d+', text):  # 小數
            return False
        
        # 包含特定關鍵字的可能是固定內容
        fixed_keywords = ['工程', '報表', '日誌', '監造', '營造', '施工', '品質', '安全', '管制', '簽名', '負責人']
        if any(keyword in text for keyword in fixed_keywords):
            return True
        
        # 包含冒號的標籤
        if '：' in text or ':' in text:
            return True
        
        return False
    
    def _extract_text_content(self, file_path: str) -> List[str]:
        """提取檔案的文字內容"""
        
        filename = os.path.basename(file_path)
        text_content = []
        
        # 從資料庫獲取文字內容
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            
            # 從report_data表獲取儲存格資料
            cursor.execute("""
                SELECT cell_data, raw_data
                FROM report_data 
                WHERE source_file_name = ?
            """, (filename,))
            
            rows = cursor.fetchall()
            
            for cell_data, raw_data in rows:
                # 處理cell_data
                if cell_data:
                    try:
                        if cell_data.startswith('{') or cell_data.startswith('['):
                            data = json.loads(cell_data)
                            text_content.extend(self._extract_text_from_json(data))
                        else:
                            text_content.append(cell_data)
                    except:
                        text_content.append(str(cell_data))
                
                # 處理raw_data
                if raw_data:
                    try:
                        if raw_data.startswith('{') or raw_data.startswith('['):
                            data = json.loads(raw_data)
                            text_content.extend(self._extract_text_from_json(data))
                        else:
                            text_content.append(raw_data)
                    except:
                        text_content.append(str(raw_data))
        
        # 清理和去重
        cleaned_content = []
        for text in text_content:
            if isinstance(text, str) and len(text.strip()) > 1:
                cleaned_text = text.strip()
                if cleaned_text not in cleaned_content:
                    cleaned_content.append(cleaned_text)
        
        return cleaned_content
    
    def _check_pattern_matches(self, text_content: List[str]) -> Dict[str, Any]:
        """檢查固定內容模式匹配"""
        
        matched_patterns = []
        missing_patterns = []
        all_patterns = []
        
        # 收集所有模式
        for category_name, category in self.fixed_patterns.items():
            if isinstance(category, dict):
                for subcategory_name, patterns in category.items():
                    for pattern in patterns:
                        all_patterns.append({
                            'category': category_name,
                            'subcategory': subcategory_name,
                            **pattern
                        })
            else:
                for pattern in category:
                    all_patterns.append({
                        'category': category_name,
                        **pattern
                    })
        
        # 檢查每個模式
        for pattern_info in all_patterns:
            pattern_text = pattern_info['pattern']
            found = False
            
            for content in text_content:
                if pattern_text in content:
                    matched_patterns.append({
                        **pattern_info,
                        'matched_in': content,
                        'exact_match': (pattern_text == content.strip())
                    })
                    found = True
                    break
            
            if not found:
                missing_patterns.append(pattern_info)
        
        return {
            'matched': matched_patterns,
            'missing': missing_patterns,
            'total_patterns': len(all_patterns),
            'match_count': len(matched_patterns),
            'miss_count': len(missing_patterns)
        }
    
    def _calculate_content_score(self, pattern_matches: Dict[str, Any]) -> float:
        """計算固定內容匹配分數"""
        
        if pattern_matches['total_patterns'] == 0:
            return 0.0
        
        # 基於權重計算分數
        total_weight = 0.0
        matched_weight = 0.0
        
        # 計算所有模式的總權重
        for pattern in pattern_matches['matched'] + pattern_matches['missing']:
            total_weight += pattern['weight']
        
        # 計算匹配模式的權重
        for pattern in pattern_matches['matched']:
            matched_weight += pattern['weight']
        
        if total_weight == 0:
            return 0.0
        
        return matched_weight / total_weight
    
    def _generate_content_details(self, text_content: List[str], 
                                pattern_matches: Dict[str, Any]) -> Dict[str, Any]:
        """生成固定內容詳細分析"""
        
        details = {
            'content_statistics': {
                'total_text_items': len(text_content),
                'unique_text_items': len(set(text_content)),
                'avg_text_length': sum(len(text) for text in text_content) / len(text_content) if text_content else 0
            },
            'pattern_statistics': {
                'total_patterns': pattern_matches['total_patterns'],
                'matched_patterns': pattern_matches['match_count'],
                'missing_patterns': pattern_matches['miss_count'],
                'match_rate': pattern_matches['match_count'] / pattern_matches['total_patterns'] if pattern_matches['total_patterns'] > 0 else 0
            },
            'category_breakdown': {},
            'key_findings': []
        }
        
        # 按類別統計匹配情況
        category_stats = defaultdict(lambda: {'matched': 0, 'total': 0})
        
        for pattern in pattern_matches['matched']:
            category = pattern['category']
            category_stats[category]['matched'] += 1
            category_stats[category]['total'] += 1
        
        for pattern in pattern_matches['missing']:
            category = pattern['category']
            category_stats[category]['total'] += 1
        
        details['category_breakdown'] = dict(category_stats)
        
        # 關鍵發現
        if pattern_matches['match_count'] > 0:
            details['key_findings'].append(f"找到 {pattern_matches['match_count']} 個標準固定內容")
        
        if pattern_matches['miss_count'] > 0:
            details['key_findings'].append(f"缺少 {pattern_matches['miss_count']} 個預期的固定內容")
        
        # 識別最重要的匹配
        high_weight_matches = [p for p in pattern_matches['matched'] if p['weight'] >= 0.8]
        if high_weight_matches:
            details['key_findings'].append(f"包含 {len(high_weight_matches)} 個高重要性的標準內容")
        
        return details
    
    def _generate_content_recommendations(self, pattern_matches: Dict[str, Any], 
                                        score: float) -> List[str]:
        """生成固定內容建議"""
        
        recommendations = []
        
        # 基於分數的建議
        if score >= 0.9:
            recommendations.append("固定內容完全符合標準，格式規範")
        elif score >= 0.7:
            recommendations.append("固定內容基本符合標準，有小幅改進空間")
        elif score >= 0.5:
            recommendations.append("固定內容部分符合標準，建議檢查缺失項目")
        else:
            recommendations.append("固定內容與標準差異較大，建議全面檢查")
        
        # 基於缺失模式的具體建議
        missing_high_weight = [p for p in pattern_matches['missing'] if p['weight'] >= 0.8]
        if missing_high_weight:
            missing_patterns = [p['pattern'] for p in missing_high_weight[:3]]
            recommendations.append(f"缺少重要的標準內容: {', '.join(missing_patterns)}")
        
        # 基於類別的建議
        category_stats = defaultdict(lambda: {'matched': 0, 'total': 0})
        for pattern in pattern_matches['matched']:
            category_stats[pattern['category']]['matched'] += 1
        for pattern in pattern_matches['matched'] + pattern_matches['missing']:
            category_stats[pattern['category']]['total'] += 1
        
        for category, stats in category_stats.items():
            if stats['total'] > 0:
                match_rate = stats['matched'] / stats['total']
                if match_rate < 0.5:
                    recommendations.append(f"{category} 類別的標準內容匹配率偏低 ({match_rate:.1%})")
        
        # 報表類型特定建議
        title_matches = [p for p in pattern_matches['matched'] if p['type'] == 'primary_title']
        if not title_matches:
            recommendations.append("未找到標準報表標題，請確認報表類型")
        
        return recommendations
    
    def get_pattern_statistics(self) -> Dict[str, Any]:
        """獲取模式統計資訊"""
        
        stats = {
            'total_categories': len(self.fixed_patterns),
            'pattern_breakdown': {},
            'pattern_types': defaultdict(int)
        }
        
        for category_name, category in self.fixed_patterns.items():
            if isinstance(category, dict):
                category_count = sum(len(patterns) for patterns in category.values())
                stats['pattern_breakdown'][category_name] = category_count
                
                for patterns in category.values():
                    for pattern in patterns:
                        stats['pattern_types'][pattern['type']] += 1
            else:
                stats['pattern_breakdown'][category_name] = len(category)
                for pattern in category:
                    stats['pattern_types'][pattern['type']] += 1
        
        return stats

def main():
    """測試固定內容驗證器"""
    print("🧪 測試固定內容驗證器")
    
    from src.database.database_manager import DatabaseManager
    
    db_manager = DatabaseManager("excel_reports.db")
    validator = FixedContentValidator(db_manager)
    
    # 顯示載入的模式統計
    stats = validator.get_pattern_statistics()
    print(f"\n📊 載入的固定內容模式:")
    for category, count in stats['pattern_breakdown'].items():
        print(f"  {category}: {count} 個模式")
    
    print(f"\n📋 模式類型分佈:")
    for pattern_type, count in stats['pattern_types'].items():
        print(f"  {pattern_type}: {count} 個")
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        result = validator.validate_fixed_content(test_file)
        print(f"\n📋 驗證結果:")
        print(f"  檔案: {os.path.basename(test_file)}")
        print(f"  匹配分數: {result['score']:.3f}")
        print(f"  匹配模式: {len(result['matched_patterns'])} 個")
        print(f"  缺失模式: {len(result['missing_patterns'])} 個")
        print(f"  建議數量: {len(result['recommendations'])}")
        
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"    {i}. {rec}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    main()