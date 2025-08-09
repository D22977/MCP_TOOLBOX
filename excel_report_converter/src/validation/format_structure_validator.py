#!/usr/bin/env python3
"""
格式結構驗證器（第一層驗證）
基於資料庫中最常見的格式作為標準範本
"""

import sys
import os
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict
import re

sys.path.append('.')
sys.path.append('..')

class FormatStructureValidator:
    """格式結構驗證器 - 第一層驗證"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.common_formats = {}  # 常見格式範本庫
        self.format_statistics = {}  # 格式統計資訊
        
        # 初始化時載入常見格式
        self._load_common_formats()
    
    def validate_format_structure(self, file_path: str) -> Dict[str, Any]:
        """執行格式結構驗證"""
        
        print(f"📊 開始格式結構驗證: {os.path.basename(file_path)}")
        
        result = {
            'layer': 'format_structure',
            'file_path': file_path,
            'validation_time': datetime.now().isoformat(),
            'score': 0.0,
            'details': {},
            'template_match': None,
            'structure_analysis': {},
            'recommendations': []
        }
        
        try:
            # 1. 分析當前檔案的結構
            current_structure = self._analyze_file_structure(file_path)
            result['structure_analysis'] = current_structure
            
            # 2. 與常見格式進行比對
            best_match, similarity_score = self._find_best_format_match(current_structure)
            result['template_match'] = best_match
            result['score'] = similarity_score
            
            # 3. 生成詳細分析
            result['details'] = self._generate_format_details(current_structure, best_match)
            
            # 4. 生成建議
            result['recommendations'] = self._generate_format_recommendations(
                current_structure, best_match, similarity_score
            )
            
            print(f"  ✅ 格式驗證完成，最佳匹配: {best_match} (相似度: {similarity_score:.2f})")
            
        except Exception as e:
            result['error'] = str(e)
            result['score'] = 0.0
            print(f"  ❌ 格式驗證失敗: {e}")
        
        return result
    
    def _load_common_formats(self):
        """載入資料庫中最常見的格式作為範本"""
        
        print("📋 載入常見格式範本...")
        
        try:
            with sqlite3.connect(self.db_manager.db_path) as conn:
                cursor = conn.cursor()
                
                # 統計工作表數量分佈
                cursor.execute("""
                    SELECT total_sheets, COUNT(*) as count, 
                           GROUP_CONCAT(file_name) as sample_files
                    FROM file_metadata 
                    WHERE total_sheets > 0
                    GROUP BY total_sheets 
                    ORDER BY count DESC
                """)
                
                sheet_count_stats = cursor.fetchall()
                
                # 統計報表類型分佈
                cursor.execute("""
                    SELECT report_type, COUNT(*) as count,
                           AVG(total_sheets) as avg_sheets,
                           AVG(total_cells) as avg_cells
                    FROM file_metadata 
                    WHERE report_type IS NOT NULL AND report_type != ''
                    GROUP BY report_type 
                    ORDER BY count DESC
                """)
                
                type_stats = cursor.fetchall()
                
                # 建立常見格式範本
                self.common_formats = {}
                self.format_statistics = {
                    'sheet_count_distribution': {},
                    'report_type_distribution': {},
                    'total_files_analyzed': 0
                }
                
                # 處理工作表數量統計
                for sheet_count, count, sample_files in sheet_count_stats:
                    format_name = f"format_{sheet_count}_sheets"
                    sample_list = sample_files.split(',') if sample_files else []
                    
                    self.common_formats[format_name] = {
                        'sheet_count': sheet_count,
                        'frequency': count,
                        'sample_files': sample_list[:3],  # 只保留前3個樣本
                        'type': 'sheet_count_template',
                        'weight': count / sum(row[1] for row in sheet_count_stats)
                    }
                    
                    self.format_statistics['sheet_count_distribution'][sheet_count] = count
                
                # 處理報表類型統計
                for report_type, count, avg_sheets, avg_cells in type_stats:
                    format_name = f"type_{report_type.replace(' ', '_')}"
                    
                    self.common_formats[format_name] = {
                        'report_type': report_type,
                        'frequency': count,
                        'avg_sheets': round(avg_sheets, 1),
                        'avg_cells': round(avg_cells, 1),
                        'type': 'report_type_template',
                        'weight': count / sum(row[1] for row in type_stats)
                    }
                    
                    self.format_statistics['report_type_distribution'][report_type] = count
                
                self.format_statistics['total_files_analyzed'] = sum(
                    row[1] for row in sheet_count_stats
                )
                
                print(f"  📊 載入 {len(self.common_formats)} 個常見格式範本")
                print(f"  📈 分析了 {self.format_statistics['total_files_analyzed']} 個檔案")
                
        except Exception as e:
            print(f"  ⚠️ 載入常見格式失敗: {e}")
            self.common_formats = {}
            self.format_statistics = {}
    
    def _analyze_file_structure(self, file_path: str) -> Dict[str, Any]:
        """分析檔案結構"""
        
        filename = os.path.basename(file_path)
        
        # 從file_metadata表獲取基本資訊
        with sqlite3.connect(self.db_manager.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT total_sheets, total_cells, report_type, file_size
                FROM file_metadata 
                WHERE file_name = ?
            """, (filename,))
            
            row = cursor.fetchone()
            if not row:
                return {'error': '檔案資料不存在於資料庫'}
            
            basic_info = {
                'sheet_count': row[0] or 0,
                'total_cells': row[1] or 0,
                'report_type': row[2] or 'unknown',
                'file_size': row[3] or 0,
                'source': 'file_metadata'
            }
            
            # 嘗試從report_data獲取工作表名稱
            cursor.execute("""
                SELECT DISTINCT sheet_name 
                FROM report_data 
                WHERE source_file_name = ?
                ORDER BY sheet_index
            """, (filename,))
            
            sheet_names = [row[0] for row in cursor.fetchall()]
            
            # 如果有工作表名稱，添加更詳細的分析
            if sheet_names:
                basic_info['sheet_names'] = sheet_names
                basic_info['avg_cells_per_sheet'] = basic_info['total_cells'] / len(sheet_names) if sheet_names else 0
                
                # 分析工作表名稱模式
                basic_info['sheet_name_patterns'] = self._analyze_sheet_name_patterns(sheet_names)
            else:
                basic_info['sheet_names'] = []
                basic_info['avg_cells_per_sheet'] = 0
                basic_info['sheet_name_patterns'] = {}
            
            # 推測報表類型
            basic_info['inferred_report_type'] = self._infer_report_type(filename, basic_info)
            
            return basic_info
    
    def _analyze_sheet_name_patterns(self, sheet_names: List[str]) -> Dict[str, Any]:
        """分析工作表名稱模式"""
        
        patterns = {
            'date_pattern_count': 0,
            'sequential_pattern': False,
            'common_prefixes': [],
            'name_length_stats': {
                'min': 0,
                'max': 0,
                'avg': 0
            }
        }
        
        if not sheet_names:
            return patterns
        
        # 檢查日期模式
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # 2024-01-01
            r'\d{2}/\d{2}',        # 01/01
            r'星期[一二三四五六日]'    # 星期一
        ]
        
        for name in sheet_names:
            for pattern in date_patterns:
                if re.search(pattern, name):
                    patterns['date_pattern_count'] += 1
                    break
        
        # 檢查順序模式
        if len(sheet_names) > 1:
            # 簡單檢查是否有數字順序
            numbers = []
            for name in sheet_names:
                nums = re.findall(r'\d+', name)
                if nums:
                    numbers.extend([int(n) for n in nums])
            
            if len(numbers) > 1:
                sorted_nums = sorted(numbers)
                if sorted_nums == list(range(sorted_nums[0], sorted_nums[-1] + 1)):
                    patterns['sequential_pattern'] = True
        
        # 名稱長度統計
        lengths = [len(name) for name in sheet_names]
        patterns['name_length_stats'] = {
            'min': min(lengths),
            'max': max(lengths),
            'avg': sum(lengths) / len(lengths)
        }
        
        return patterns
    
    def _infer_report_type(self, filename: str, structure: Dict[str, Any]) -> str:
        """推測報表類型"""
        
        filename_lower = filename.lower()
        
        # 基於檔案名稱推測
        if '監造' in filename:
            if '日報' in filename:
                return '監造日報'
            elif '週報' in filename:
                return '監造週報'
            elif '月報' in filename:
                return '監造月報'
            else:
                return '監造報表'
        elif '營造' in filename:
            if '日報' in filename:
                return '營造日報'
            elif '週報' in filename:
                return '營造週報'
            elif '月報' in filename:
                return '營造月報'
            else:
                return '營造報表'
        
        # 基於結構特徵推測
        sheet_count = structure.get('sheet_count', 0)
        
        if sheet_count > 20:
            return '日報表'  # 通常日報表有很多工作表
        elif sheet_count > 5:
            return '週報表'
        elif sheet_count <= 3:
            return '月報表'
        
        return 'unknown'
    
    def _find_best_format_match(self, current_structure: Dict[str, Any]) -> Tuple[str, float]:
        """找出最佳格式匹配"""
        
        if 'error' in current_structure:
            return 'unknown', 0.0
        
        best_match = 'unknown'
        best_score = 0.0
        
        current_sheet_count = current_structure.get('sheet_count', 0)
        current_total_cells = current_structure.get('total_cells', 0)
        current_report_type = current_structure.get('inferred_report_type', 'unknown')
        
        # 與每個常見格式進行比對
        for format_name, format_info in self.common_formats.items():
            similarity = 0.0
            
            if format_info['type'] == 'sheet_count_template':
                # 基於工作表數量的相似度
                template_sheet_count = format_info['sheet_count']
                if template_sheet_count > 0:
                    sheet_similarity = 1.0 - abs(current_sheet_count - template_sheet_count) / max(current_sheet_count, template_sheet_count)
                    similarity = sheet_similarity * format_info['weight']
            
            elif format_info['type'] == 'report_type_template':
                # 基於報表類型的相似度
                template_type = format_info['report_type']
                if template_type in current_report_type or current_report_type in template_type:
                    similarity = 0.9 * format_info['weight']
                
                # 加上結構相似度
                template_avg_cells = format_info.get('avg_cells', 0)
                if template_avg_cells > 0 and current_total_cells > 0:
                    cell_similarity = 1.0 - abs(current_total_cells - template_avg_cells) / max(current_total_cells, template_avg_cells)
                    similarity += cell_similarity * 0.3 * format_info['weight']
            
            if similarity > best_score:
                best_score = similarity
                best_match = format_name
        
        return best_match, min(best_score, 1.0)  # 確保分數不超過1.0
    
    def _generate_format_details(self, current_structure: Dict[str, Any], best_match: str) -> Dict[str, Any]:
        """生成格式詳細分析"""
        
        details = {
            'current_structure': {
                'sheet_count': current_structure.get('sheet_count', 0),
                'total_cells': current_structure.get('total_cells', 0),
                'avg_cells_per_sheet': current_structure.get('avg_cells_per_sheet', 0),
                'inferred_type': current_structure.get('inferred_report_type', 'unknown'),
                'sheet_name_patterns': current_structure.get('sheet_name_patterns', {})
            },
            'matched_template': {},
            'comparison': {}
        }
        
        # 匹配範本資訊
        if best_match in self.common_formats:
            template_info = self.common_formats[best_match]
            details['matched_template'] = {
                'name': best_match,
                'type': template_info['type'],
                'frequency': template_info['frequency'],
                'weight': template_info['weight']
            }
            
            # 添加範本特定資訊
            if template_info['type'] == 'sheet_count_template':
                details['matched_template']['sheet_count'] = template_info['sheet_count']
                details['matched_template']['sample_files'] = template_info.get('sample_files', [])
            elif template_info['type'] == 'report_type_template':
                details['matched_template']['report_type'] = template_info['report_type']
                details['matched_template']['avg_sheets'] = template_info.get('avg_sheets', 0)
                details['matched_template']['avg_cells'] = template_info.get('avg_cells', 0)
        
        # 比較分析
        if best_match in self.common_formats:
            template_info = self.common_formats[best_match]
            
            if template_info['type'] == 'sheet_count_template':
                expected_sheets = template_info['sheet_count']
                actual_sheets = current_structure.get('sheet_count', 0)
                details['comparison']['sheet_count_diff'] = actual_sheets - expected_sheets
                details['comparison']['sheet_count_match'] = (actual_sheets == expected_sheets)
            
            elif template_info['type'] == 'report_type_template':
                expected_cells = template_info.get('avg_cells', 0)
                actual_cells = current_structure.get('total_cells', 0)
                if expected_cells > 0:
                    details['comparison']['cell_count_ratio'] = actual_cells / expected_cells
                    details['comparison']['cell_count_deviation'] = abs(actual_cells - expected_cells) / expected_cells
        
        return details
    
    def _generate_format_recommendations(self, current_structure: Dict[str, Any], 
                                       best_match: str, similarity_score: float) -> List[str]:
        """生成格式建議"""
        
        recommendations = []
        
        # 基於相似度分數的建議
        if similarity_score < 0.5:
            recommendations.append("格式與常見範本差異較大，建議檢查檔案結構是否正確")
        elif similarity_score < 0.7:
            recommendations.append("格式與標準範本有一定差異，建議進行格式標準化")
        elif similarity_score < 0.9:
            recommendations.append("格式基本符合標準，有小幅改進空間")
        else:
            recommendations.append("格式完全符合標準範本")
        
        # 基於結構特徵的建議
        sheet_count = current_structure.get('sheet_count', 0)
        total_cells = current_structure.get('total_cells', 0)
        
        if sheet_count == 0:
            recommendations.append("檔案沒有工作表，請檢查檔案完整性")
        elif sheet_count > 50:
            recommendations.append("工作表數量過多，可能影響處理效能")
        
        if total_cells == 0:
            recommendations.append("檔案沒有資料，請檢查檔案內容")
        elif total_cells > 100000:
            recommendations.append("資料量較大，建議優化檔案結構")
        
        # 基於工作表名稱模式的建議
        name_patterns = current_structure.get('sheet_name_patterns', {})
        if name_patterns.get('date_pattern_count', 0) > 0:
            recommendations.append("檢測到日期模式工作表，適合使用快照驗證機制")
        
        if name_patterns.get('sequential_pattern', False):
            recommendations.append("檢測到順序模式工作表，結構較為規整")
        
        return recommendations
    
    def get_format_statistics(self) -> Dict[str, Any]:
        """獲取格式統計資訊"""
        return {
            'common_formats': self.common_formats,
            'statistics': self.format_statistics,
            'total_templates': len(self.common_formats)
        }
    
    def update_format_templates(self):
        """更新格式範本（重新載入資料庫統計）"""
        self._load_common_formats()

def main():
    """測試格式結構驗證器"""
    print("🧪 測試格式結構驗證器")
    
    from src.database.database_manager import DatabaseManager
    
    db_manager = DatabaseManager("excel_reports.db")
    validator = FormatStructureValidator(db_manager)
    
    # 顯示載入的常見格式
    stats = validator.get_format_statistics()
    print(f"\n📊 載入的常見格式範本:")
    for format_name, format_info in stats['common_formats'].items():
        print(f"  {format_name}: {format_info['frequency']} 個檔案 (權重: {format_info['weight']:.3f})")
    
    # 測試檔案
    test_file = "file_convert/營造日周月報表/日報表/113.02/2024-02-01~2024-02-29(c)_海軍馬祖基地指揮部住辦大樓新建工程_write.xlsx"
    
    if os.path.exists(test_file):
        result = validator.validate_format_structure(test_file)
        print(f"\n📋 驗證結果:")
        print(f"  檔案: {os.path.basename(test_file)}")
        print(f"  最佳匹配: {result['template_match']}")
        print(f"  相似度分數: {result['score']:.3f}")
        print(f"  建議數量: {len(result['recommendations'])}")
        
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"    {i}. {rec}")
    else:
        print(f"⚠️ 測試檔案不存在: {test_file}")

if __name__ == '__main__':
    main()