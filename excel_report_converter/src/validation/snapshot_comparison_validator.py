#!/usr/bin/env python3
"""
快照比對驗證器（第四層驗證）
建立監造營造報表配對機制（相同日期），實作跨報表關鍵欄位比對
"""

import sys
import os
import sqlite3
import json
import re
from datetime import datetime, date, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict

sys.path.append('.')
sys.path.append('..')

class SnapshotComparisonValidator:
    """快照比對驗證器 - 第四層驗證"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.comparison_rules = {}  # 比對規則
        self.field_mappings = {}  # 欄位對應關係
        
        # 初始化比對規則
        self._initialize_comparison_rules()
    
    def validate_snapshot_comparison(self, file_path: str) -> Dict[str, Any]:
        """執行快照比對驗證"""
        
        print(f"📸 開始快照比對驗證: {os.path.basename(file_path)}")
        
        result = {
            'layer': 'snapshot_comparison',
            'file_path': file_path,
            'validation_time': datetime.now().isoformat(),
            'score': 0.0,
            'details': {},
            'paired_snapshots': [],
            'comparison_results': [],
            'recommendations': []
        }
        
        try:
            # 1. 識別當前檔案的基本資訊
            file_info = self._extract_file_info(file_path)
            result['details']['file_info'] = file_info
            
            if not file_info.get('date'):
                result['details']['error'] = '無法識別報表日期'
                result['score'] = 0.0
                result['recommendations'].append('無法識別報表日期，無法進行快照比對')
                return result
            
            # 2. 尋找相同日期的配對檔案
            paired_files = self._find_paired_snapshots(file_info)
            result['paired_snapshots'] = paired_files
            result['details']['paired_count'] = len(paired_files)
            
            # 3. 執行快照比對
            comparison_results = []
            for paired_file in paired_files:
                comparison = self._compare_snapshots(file_path, paired_file)
                comparison_results.append(comparison)
            
            result['comparison_results'] = comparison_results
            
            # 4. 計算比對分數
            result['score'] = self._calculate_comparison_score(comparison_results)
            
            # 5. 生成詳細分析
            result['details'].update(self._generate_comparison_details(
                file_info, paired_files, comparison_results
            ))
            
            # 6. 生成建議
            result['recommendations'] = self._generate_comparison_recommendations(
                file_info, comparison_results, result['score']
            )
            
            print(f"  ✅ 快照比對完成，找到 {len(paired_files)} 個配對檔案，分數: {result['score']:.2f}")
            
        except Exception as e:
            result['error'] = str(e)
            result['score'] = 0.0
            print(f"  ❌ 快照比對失敗: {e}")
        
        return result
    
    def _initialize_comparison_rules(self):
        """初始化快照比對規則"""
        
        print("🔧 初始化快照比對規則...")
        
        # 監造營造報表的關鍵欄位對應關係
        self.field_mappings = {
            'construction_to_supervision': {
                '工程名稱': '工程名稱',
                '承攬廠商名稱': '監造單位',
                '填報日期': '填報日期',
                '本日天氣': '本日天氣',
                '施工內容': '監造內容',
                '施工進度': '監造進度',
                '品質管制': '品質管制',
                '安全管制': '安全管制',
                '工地負責人': '監造工程師'
            },
            'supervision_to_construction': {
                '工程名稱': '工程名稱',
                '監造單位': '承攬廠商名稱',
                '填報日期': '填報日期',
                '本日天氣': '本日天氣',
                '監造內容': '施工內容',
                '監造進度': '施工進度',
                '品質管制': '品質管制',
                '安全管制': '安全管制',
                '監造工程師': '工地負責人'
            }
        }
        
        # 比對規則
        self.comparison_rules = {
            'critical_fields': {
                # 必須完全一致的欄位
                'exact_match': ['工程名稱', '填報日期', '本日天氣'],
                'weight': 0.4
            },
            'related_fields': {
                # 相關但可能不同的欄位
                'content_similarity': ['施工內容', '監造內容', '施工進度', '監造進度'],
                'weight': 0.3
            },
            'quality_safety': {
                # 品質安全相關欄位
                'consistency_check': ['品質管制', '安全管制'],
                'weight': 0.2
            },
            'personnel': {
                # 人員相關欄位
                'role_mapping': ['工地負責人', '監造工程師', '承攬廠商名稱', '監造單位'],
                'weight': 0.1
            }
        }
        
        print(f"  🔧 載入 {len(self.field_mappings)} 組欄位對應關係")
        print(f"  📋 設定 {len(self.comparison_rules)} 類比對規則")
    
    def _extract_file_info(self, file_path: str) -> Dict[str, Any]:
        """提取檔案基本資訊"""
        
        filename = os.path.basename(file_path)
        
        file_info = {
            'filename': filename,
            'file_path': file_path,
            'date': None,
            'report_type': 'unknown',
            'date_range': None
        }
        
        # 從檔案名稱提取日期和類型
        # 格式: 2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx
        
        # 提取日期範圍
        date_range_match = re.search(r'(\d{4}-\d{2}-\d{2})~(\d{4}-\d{2}-\d{2})', filename)
        if date_range_match:
            start_date = date_range_match.group(1)
            end_date = date_range_match.group(2)
            file_info['date_range'] = (start_date, end_date)
            file_info['date'] = start_date  # 使用開始日期作為主要日期
        
        # 提取單一日期
        single_date_match = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
        if single_date_match and not file_info['date']:
            file_info['date'] = single_date_match.group(1)
        
        # 識別報表類型
        if '(c)' in filename or '營造' in filename:
            file_info['report_type'] = '營造日報'
        elif '(s)' in filename or '監造' in filename:
            file_info['report_type'] = '監造日報'
        elif '(i)' in filename:
            file_info['report_type'] = '監造日報'  # (i) 通常表示監造
        
        # 從資料庫獲取額外資訊
        try:
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT report_type, report_date, fill_date
                    FROM report_data 
                    WHERE source_file_name = ?
                    LIMIT 1
                """, (filename,))
                
                row = cursor.fetchone()
                if row:
                    db_report_type, db_report_date, db_fill_date = row
                    if db_report_type and file_info['report_type'] == 'unknown':
                        file_info['report_type'] = db_report_type
                    if db_fill_date and not file_info['date']:
                        file_info['date'] = db_fill_date
        except Exception as e:
            print(f"  ⚠️ 從資料庫獲取檔案資訊失敗: {e}")
        
        return file_info
    
    def _find_paired_snapshots(self, file_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """尋找相同日期的配對檔案"""
        
        target_date = file_info.get('date')
        current_type = file_info.get('report_type')
        current_filename = file_info.get('filename')
        
        if not target_date:
            return []
        
        paired_files = []
        
        try:
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # 確定要尋找的配對類型
                if '營造' in current_type:
                    target_types = ['監造日報', '監造報表']
                elif '監造' in current_type:
                    target_types = ['營造日報', '營造報表']
                else:
                    target_types = ['營造日報', '監造日報', '營造報表', '監造報表']
                
                # 查詢相同日期的配對檔案
                placeholders = ','.join(['?' for _ in target_types])
                query = f"""
                    SELECT DISTINCT source_file_name, report_type, fill_date, report_date
                    FROM report_data 
                    WHERE (fill_date = ? OR report_date = ?)
                    AND report_type IN ({placeholders})
                    AND source_file_name != ?
                """
                
                params = [target_date, target_date] + target_types + [current_filename]
                cursor.execute(query, params)
                
                rows = cursor.fetchall()
                
                for filename, report_type, fill_date, report_date in rows:
                    paired_info = {
                        'filename': filename,
                        'report_type': report_type,
                        'date': fill_date or report_date,
                        'match_type': 'exact_date' if (fill_date == target_date or report_date == target_date) else 'close_date'
                    }
                    paired_files.append(paired_info)
                
                # 如果沒找到精確匹配，嘗試尋找日期範圍內的檔案
                if not paired_files and file_info.get('date_range'):
                    start_date, end_date = file_info['date_range']
                    
                    query = f"""
                        SELECT DISTINCT source_file_name, report_type, fill_date, report_date
                        FROM report_data 
                        WHERE ((fill_date BETWEEN ? AND ?) OR (report_date BETWEEN ? AND ?))
                        AND report_type IN ({placeholders})
                        AND source_file_name != ?
                    """
                    
                    params = [start_date, end_date, start_date, end_date] + target_types + [current_filename]
                    cursor.execute(query, params)
                    
                    rows = cursor.fetchall()
                    
                    for filename, report_type, fill_date, report_date in rows:
                        paired_info = {
                            'filename': filename,
                            'report_type': report_type,
                            'date': fill_date or report_date,
                            'match_type': 'date_range'
                        }
                        paired_files.append(paired_info)
        
        except Exception as e:
            print(f"  ⚠️ 查詢配對檔案失敗: {e}")
        
        return paired_files
    
    def _compare_snapshots(self, file1_path: str, paired_file: Dict[str, Any]) -> Dict[str, Any]:
        """比較兩個快照檔案"""
        
        file1_name = os.path.basename(file1_path)
        file2_name = paired_file['filename']
        
        comparison_result = {
            'file1': file1_name,
            'file2': file2_name,
            'file2_type': paired_file['report_type'],
            'match_type': paired_file['match_type'],
            'similarity_score': 0.0,
            'field_comparisons': {},
            'key_differences': [],
            'consistency_issues': []
        }
        
        try:
            # 獲取兩個檔案的資料
            file1_data = self._extract_file_data(file1_name)
            file2_data = self._extract_file_data(file2_name)
            
            if not file1_data or not file2_data:
                comparison_result['error'] = '無法獲取檔案資料'
                return comparison_result
            
            # 確定欄位對應關係
            mapping_key = self._determine_mapping_key(file1_data, file2_data)
            field_mapping = self.field_mappings.get(mapping_key, {})
            
            # 執行各類欄位比對
            field_scores = {}
            
            for rule_name, rule_config in self.comparison_rules.items():
                rule_score = self._compare_by_rule(
                    file1_data, file2_data, rule_config, field_mapping
                )
                field_scores[rule_name] = rule_score
                comparison_result['field_comparisons'][rule_name] = rule_score
            
            # 計算總體相似度
            total_score = 0.0
            total_weight = 0.0
            
            for rule_name, score_info in field_scores.items():
                weight = self.comparison_rules[rule_name]['weight']
                score = score_info.get('score', 0.0)
                total_score += score * weight
                total_weight += weight
            
            comparison_result['similarity_score'] = total_score / total_weight if total_weight > 0 else 0.0
            
            # 識別關鍵差異
            comparison_result['key_differences'] = self._identify_key_differences(field_scores)
            
            # 檢查一致性問題
            comparison_result['consistency_issues'] = self._check_consistency_issues(
                file1_data, file2_data, field_mapping
            )
            
        except Exception as e:
            comparison_result['error'] = str(e)
        
        return comparison_result
    
    def _extract_file_data(self, filename: str) -> Dict[str, Any]:
        """提取檔案資料"""
        
        file_data = {}
        
        try:
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # 獲取檔案的所有資料
                cursor.execute("""
                    SELECT cell_data, raw_data, sheet_name
                    FROM report_data 
                    WHERE source_file_name = ?
                """, (filename,))
                
                rows = cursor.fetchall()
                
                all_text_content = []
                sheet_data = defaultdict(list)
                
                for cell_data, raw_data, sheet_name in rows:
                    # 處理儲存格資料
                    for data in [cell_data, raw_data]:
                        if data:
                            try:
                                if data.startswith('{') or data.startswith('['):
                                    parsed_data = json.loads(data)
                                    texts = self._extract_text_from_json(parsed_data)
                                    all_text_content.extend(texts)
                                    sheet_data[sheet_name].extend(texts)
                                else:
                                    all_text_content.append(str(data))
                                    sheet_data[sheet_name].append(str(data))
                            except:
                                all_text_content.append(str(data))
                                sheet_data[sheet_name].append(str(data))
                
                file_data = {
                    'filename': filename,
                    'all_content': all_text_content,
                    'sheet_data': dict(sheet_data),
                    'extracted_fields': self._extract_key_fields(all_text_content)
                }
        
        except Exception as e:
            print(f"  ⚠️ 提取檔案資料失敗 {filename}: {e}")
        
        return file_data
    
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
    
    def _extract_key_fields(self, content: List[str]) -> Dict[str, str]:
        """從內容中提取關鍵欄位"""
        
        fields = {}
        
        # 定義關鍵欄位的識別模式
        field_patterns = {
            '工程名稱': r'工程名稱[：:]\s*(.+)',
            '填報日期': r'填報日期[：:]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
            '本日天氣': r'本日天氣[：:]\s*(.+)',
            '承攬廠商名稱': r'承攬廠商名稱[：:]\s*(.+)',
            '監造單位': r'監造單位[：:]\s*(.+)',
            '工地負責人': r'工地負責人[：:]\s*(.+)',
            '監造工程師': r'監造工程師[：:]\s*(.+)'
        }
        
        # 在內容中搜尋關鍵欄位
        for text in content:
            for field_name, pattern in field_patterns.items():
                match = re.search(pattern, text)
                if match and field_name not in fields:
                    fields[field_name] = match.group(1).strip()
        
        return fields
    
    def _determine_mapping_key(self, file1_data: Dict, file2_data: Dict) -> str:
        """確定欄位對應關係的鍵值"""
        
        # 基於檔案內容判斷對應關係
        file1_content = ' '.join(file1_data.get('all_content', []))
        file2_content = ' '.join(file2_data.get('all_content', []))
        
        file1_is_construction = '承攬廠商' in file1_content or '施工' in file1_content
        file1_is_supervision = '監造單位' in file1_content or '監造' in file1_content
        
        file2_is_construction = '承攬廠商' in file2_content or '施工' in file2_content
        file2_is_supervision = '監造單位' in file2_content or '監造' in file2_content
        
        if file1_is_construction and file2_is_supervision:
            return 'construction_to_supervision'
        elif file1_is_supervision and file2_is_construction:
            return 'supervision_to_construction'
        else:
            return 'construction_to_supervision'  # 預設
    
    def _compare_by_rule(self, file1_data: Dict, file2_data: Dict, 
                        rule_config: Dict, field_mapping: Dict) -> Dict[str, Any]:
        """根據規則比對檔案"""
        
        rule_result = {
            'score': 0.0,
            'details': {},
            'matches': [],
            'differences': []
        }
        
        file1_fields = file1_data.get('extracted_fields', {})
        file2_fields = file2_data.get('extracted_fields', {})
        
        if 'exact_match' in rule_config:
            # 精確匹配檢查
            exact_fields = rule_config['exact_match']
            matches = 0
            total = len(exact_fields)
            
            for field in exact_fields:
                mapped_field = field_mapping.get(field, field)
                value1 = file1_fields.get(field, '')
                value2 = file2_fields.get(mapped_field, '')
                
                if value1 and value2 and value1.strip() == value2.strip():
                    matches += 1
                    rule_result['matches'].append(f"{field}: {value1}")
                else:
                    rule_result['differences'].append(f"{field}: '{value1}' vs '{value2}'")
            
            rule_result['score'] = matches / total if total > 0 else 0.0
            rule_result['details']['exact_matches'] = f"{matches}/{total}"
        
        elif 'content_similarity' in rule_config:
            # 內容相似度檢查
            similarity_fields = rule_config['content_similarity']
            similarities = []
            
            for field in similarity_fields:
                mapped_field = field_mapping.get(field, field)
                value1 = file1_fields.get(field, '')
                value2 = file2_fields.get(mapped_field, '')
                
                if value1 and value2:
                    similarity = self._calculate_text_similarity(value1, value2)
                    similarities.append(similarity)
                    
                    if similarity > 0.7:
                        rule_result['matches'].append(f"{field}: {similarity:.2f} 相似度")
                    else:
                        rule_result['differences'].append(f"{field}: 相似度偏低 ({similarity:.2f})")
            
            rule_result['score'] = sum(similarities) / len(similarities) if similarities else 0.0
            rule_result['details']['avg_similarity'] = rule_result['score']
        
        else:
            # 其他規則的預設處理
            rule_result['score'] = 0.5  # 預設分數
        
        return rule_result
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """計算文字相似度"""
        
        if not text1 or not text2:
            return 0.0
        
        # 簡單的字符相似度計算
        text1 = text1.lower().strip()
        text2 = text2.lower().strip()
        
        if text1 == text2:
            return 1.0
        
        # 計算共同字符數
        common_chars = set(text1) & set(text2)
        total_chars = set(text1) | set(text2)
        
        if not total_chars:
            return 0.0
        
        return len(common_chars) / len(total_chars)
    
    def _identify_key_differences(self, field_scores: Dict[str, Any]) -> List[str]:
        """識別關鍵差異"""
        
        differences = []
        
        for rule_name, score_info in field_scores.items():
            score = score_info.get('score', 0.0)
            rule_differences = score_info.get('differences', [])
            
            if score < 0.5:
                differences.append(f"{rule_name} 規則匹配度偏低 ({score:.2f})")
            
            differences.extend(rule_differences[:2])  # 限制數量
        
        return differences[:5]  # 只返回前5個關鍵差異
    
    def _check_consistency_issues(self, file1_data: Dict, file2_data: Dict, 
                                field_mapping: Dict) -> List[str]:
        """檢查一致性問題"""
        
        issues = []
        
        file1_fields = file1_data.get('extracted_fields', {})
        file2_fields = file2_data.get('extracted_fields', {})
        
        # 檢查日期一致性
        date1 = file1_fields.get('填報日期', '')
        date2 = file2_fields.get('填報日期', '')
        
        if date1 and date2 and date1 != date2:
            issues.append(f"填報日期不一致: {date1} vs {date2}")
        
        # 檢查工程名稱一致性
        project1 = file1_fields.get('工程名稱', '')
        project2 = file2_fields.get('工程名稱', '')
        
        if project1 and project2 and project1 != project2:
            issues.append(f"工程名稱不一致: {project1} vs {project2}")
        
        return issues
    
    def _calculate_comparison_score(self, comparison_results: List[Dict]) -> float:
        """計算快照比對總分"""
        
        if not comparison_results:
            return 0.0
        
        # 計算平均相似度分數
        total_score = 0.0
        valid_comparisons = 0
        
        for result in comparison_results:
            if 'error' not in result:
                total_score += result.get('similarity_score', 0.0)
                valid_comparisons += 1
        
        return total_score / valid_comparisons if valid_comparisons > 0 else 0.0
    
    def _generate_comparison_details(self, file_info: Dict, paired_files: List, 
                                   comparison_results: List) -> Dict[str, Any]:
        """生成比對詳細分析"""
        
        details = {
            'comparison_summary': {
                'target_date': file_info.get('date'),
                'target_type': file_info.get('report_type'),
                'paired_files_count': len(paired_files),
                'successful_comparisons': len([r for r in comparison_results if 'error' not in r])
            },
            'pairing_analysis': {},
            'similarity_distribution': {},
            'common_issues': []
        }
        
        # 配對分析
        if paired_files:
            pairing_types = Counter(pf['match_type'] for pf in paired_files)
            report_types = Counter(pf['report_type'] for pf in paired_files)
            
            details['pairing_analysis'] = {
                'match_types': dict(pairing_types),
                'report_types': dict(report_types)
            }
        
        # 相似度分佈
        if comparison_results:
            similarities = [r.get('similarity_score', 0.0) for r in comparison_results if 'error' not in r]
            if similarities:
                details['similarity_distribution'] = {
                    'min': min(similarities),
                    'max': max(similarities),
                    'avg': sum(similarities) / len(similarities),
                    'count': len(similarities)
                }
        
        # 常見問題
        all_issues = []
        for result in comparison_results:
            all_issues.extend(result.get('key_differences', []))
            all_issues.extend(result.get('consistency_issues', []))
        
        if all_issues:
            issue_counter = Counter(all_issues)
            details['common_issues'] = issue_counter.most_common(3)
        
        return details
    
    def _generate_comparison_recommendations(self, file_info: Dict, 
                                           comparison_results: List, 
                                           score: float) -> List[str]:
        """生成快照比對建議"""
        
        recommendations = []
        
        # 基於分數的建議
        if score >= 0.8:
            recommendations.append("快照比對結果優良，監造營造資料高度一致")
        elif score >= 0.6:
            recommendations.append("快照比對結果良好，有小幅差異需要注意")
        elif score >= 0.4:
            recommendations.append("快照比對發現明顯差異，建議檢查關鍵欄位")
        else:
            recommendations.append("快照比對發現嚴重不一致，需要全面檢查")
        
        # 基於配對情況的建議
        if not comparison_results:
            recommendations.append("未找到配對檔案，無法進行交叉驗證")
        elif len(comparison_results) == 1:
            recommendations.append("找到1個配對檔案，建議增加更多配對進行驗證")
        else:
            recommendations.append(f"找到{len(comparison_results)}個配對檔案，交叉驗證較為完整")
        
        # 基於具體問題的建議
        all_differences = []
        all_issues = []
        
        for result in comparison_results:
            all_differences.extend(result.get('key_differences', []))
            all_issues.extend(result.get('consistency_issues', []))
        
        if all_issues:
            recommendations.append("發現一致性問題，建議檢查日期和工程名稱")
        
        if all_differences:
            common_diff = Counter(all_differences).most_common(1)
            if common_diff:
                recommendations.append(f"常見差異: {common_diff[0][0]}")
        
        return recommendations

def main():
    """測試快照比對驗證器"""
    print("🧪 測試快照比對驗證器")
    
    from src.database.database_manager import DatabaseManager
    
    db_manager = DatabaseManager("excel_reports.db")
    validator = SnapshotComparisonValidator(db_manager)
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        result = validator.validate_snapshot_comparison(test_file)
        print(f"\n📋 驗證結果:")
        print(f"  檔案: {os.path.basename(test_file)}")
        print(f"  比對分數: {result['score']:.3f}")
        print(f"  配對檔案: {len(result['paired_snapshots'])} 個")
        print(f"  比對結果: {len(result['comparison_results'])} 個")
        print(f"  建議數量: {len(result['recommendations'])}")
        
        if result['details'].get('file_info'):
            file_info = result['details']['file_info']
            print(f"\n📄 檔案資訊:")
            print(f"  日期: {file_info.get('date')}")
            print(f"  類型: {file_info.get('report_type')}")
            print(f"  日期範圍: {file_info.get('date_range')}")
        
        print(f"\n💡 建議:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"  {i}. {rec}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    main()