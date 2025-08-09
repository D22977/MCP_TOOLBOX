"""
格式快照生成器
記錄完整的工作表結構和樣式資訊，用於後續的格式比對和復原
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime

from database.models import DatabaseManager, ReportData


class SnapshotGenerator:
    """格式快照生成器"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def generate_snapshot(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成完整的格式快照
        
        Args:
            parsed_data: 解析後的 Excel 資料
            
        Returns:
            格式快照字典
        """
        snapshot = {
            'snapshot_id': self._generate_snapshot_id(),
            'created_at': datetime.now().isoformat(),
            'source_file': {
                'filename': parsed_data.get('filename'),
                'filepath': parsed_data.get('filepath'),
                'file_hash': parsed_data.get('file_hash'),
                'report_type': parsed_data.get('report_type')
            },
            'structure': self._extract_structure_info(parsed_data),
            'field_mapping': self._extract_field_mapping(parsed_data),
            'style_info': self._extract_style_info(parsed_data),
            'metadata': self._extract_metadata(parsed_data)
        }
        
        return snapshot
    
    def _extract_structure_info(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """擷取結構資訊"""
        structure = {
            'total_sheets': parsed_data.get('total_sheets', 0),
            'sheets': []
        }
        
        for sheet in parsed_data.get('sheets', []):
            sheet_structure = {
                'sheet_name': sheet.get('sheet_name'),
                'sheet_index': sheet.get('sheet_index'),
                'is_cover': sheet.get('is_cover', False),
                'dimensions': sheet.get('dimensions', {}),
                'cell_count': len(sheet.get('cell_data', {})),
                'data_range': self._calculate_data_range(sheet.get('cell_data', {})),
                'column_info': self._analyze_columns(sheet.get('cell_data', {})),
                'row_info': self._analyze_rows(sheet.get('cell_data', {}))
            }
            structure['sheets'].append(sheet_structure)
        
        return structure
    
    def _extract_field_mapping(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """擷取欄位對應資訊"""
        field_mapping = {
            'identified_fields': {},
            'field_positions': {},
            'header_rows': {},
            'data_rows': {}
        }
        
        for sheet in parsed_data.get('sheets', []):
            if sheet.get('is_cover', False):
                continue
            
            sheet_name = sheet.get('sheet_name')
            cell_data = sheet.get('cell_data', {})
            
            # 識別標題行和資料行
            headers, data_rows = self._identify_headers_and_data(cell_data)
            
            field_mapping['identified_fields'][sheet_name] = self._identify_key_fields(cell_data)
            field_mapping['field_positions'][sheet_name] = self._map_field_positions(headers)
            field_mapping['header_rows'][sheet_name] = headers
            field_mapping['data_rows'][sheet_name] = data_rows
        
        return field_mapping
    
    def _extract_style_info(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """擷取樣式資訊"""
        style_info = {
            'font_styles': {},
            'fill_styles': {},
            'border_styles': {},
            'alignment_styles': {},
            'number_formats': {}
        }
        
        for sheet in parsed_data.get('sheets', []):
            sheet_name = sheet.get('sheet_name')
            cell_data = sheet.get('cell_data', {})
            
            sheet_styles = {
                'fonts': {},
                'fills': {},
                'borders': {},
                'alignments': {},
                'formats': {}
            }
            
            for cell_ref, cell_info in cell_data.items():
                # 收集字體樣式
                font_info = cell_info.get('font', {})
                if font_info:
                    font_key = self._create_style_key(font_info)
                    sheet_styles['fonts'][font_key] = font_info
                
                # 收集填充樣式
                fill_info = cell_info.get('fill', {})
                if fill_info and fill_info.get('pattern_type'):
                    fill_key = self._create_style_key(fill_info)
                    sheet_styles['fills'][fill_key] = fill_info
                
                # 收集邊框樣式
                border_info = cell_info.get('border', {})
                if border_info and any(border_info.values()):
                    border_key = self._create_style_key(border_info)
                    sheet_styles['borders'][border_key] = border_info
                
                # 收集對齊樣式
                alignment_info = cell_info.get('alignment', {})
                if alignment_info:
                    alignment_key = self._create_style_key(alignment_info)
                    sheet_styles['alignments'][alignment_key] = alignment_info
                
                # 收集數字格式
                number_format = cell_info.get('number_format')
                if number_format and number_format != 'General':
                    sheet_styles['formats'][number_format] = {
                        'format': number_format,
                        'cells': sheet_styles['formats'].get(number_format, {}).get('cells', []) + [cell_ref]
                    }
            
            style_info['font_styles'][sheet_name] = sheet_styles['fonts']
            style_info['fill_styles'][sheet_name] = sheet_styles['fills']
            style_info['border_styles'][sheet_name] = sheet_styles['borders']
            style_info['alignment_styles'][sheet_name] = sheet_styles['alignments']
            style_info['number_formats'][sheet_name] = sheet_styles['formats']
        
        return style_info
    
    def _extract_metadata(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """擷取元資料"""
        return {
            'file_size': parsed_data.get('file_size'),
            'parsed_at': parsed_data.get('parsed_at'),
            'total_cells': sum(len(sheet.get('cell_data', {})) for sheet in parsed_data.get('sheets', [])),
            'has_formulas': self._check_for_formulas(parsed_data),
            'data_types': self._analyze_data_types(parsed_data),
            'encoding_info': 'UTF-8',  # Excel 檔案通常是 UTF-8
            'version_info': self._detect_excel_version(parsed_data)
        }
    
    def _calculate_data_range(self, cell_data: Dict[str, Any]) -> Dict[str, Any]:
        """計算資料範圍"""
        if not cell_data:
            return {'start': 'A1', 'end': 'A1', 'rows': 0, 'columns': 0}
        
        rows = []
        columns = []
        
        for cell_ref in cell_data.keys():
            # 解析儲存格位置
            import re
            match = re.match(r'([A-Z]+)(\d+)', cell_ref)
            if match:
                col_letter = match.group(1)
                row_num = int(match.group(2))
                
                rows.append(row_num)
                # 將字母轉換為數字
                col_num = sum((ord(c) - ord('A') + 1) * (26 ** i) for i, c in enumerate(reversed(col_letter)))
                columns.append(col_num)
        
        if rows and columns:
            min_row, max_row = min(rows), max(rows)
            min_col, max_col = min(columns), max(columns)
            
            # 將數字轉換回字母
            def num_to_col(n):
                result = ""
                while n > 0:
                    n -= 1
                    result = chr(n % 26 + ord('A')) + result
                    n //= 26
                return result
            
            return {
                'start': f"{num_to_col(min_col)}{min_row}",
                'end': f"{num_to_col(max_col)}{max_row}",
                'rows': max_row - min_row + 1,
                'columns': max_col - min_col + 1
            }
        
        return {'start': 'A1', 'end': 'A1', 'rows': 0, 'columns': 0}
    
    def _analyze_columns(self, cell_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析欄位資訊"""
        columns = {}
        
        for cell_ref, cell_info in cell_data.items():
            col_letter = cell_info.get('column_letter', '')
            if col_letter:
                if col_letter not in columns:
                    columns[col_letter] = {
                        'column': col_letter,
                        'cell_count': 0,
                        'data_types': set(),
                        'has_header': False,
                        'sample_values': []
                    }
                
                columns[col_letter]['cell_count'] += 1
                columns[col_letter]['data_types'].add(cell_info.get('data_type', 'str'))
                
                # 收集樣本值
                value = cell_info.get('value', '')
                if len(columns[col_letter]['sample_values']) < 3 and value:
                    columns[col_letter]['sample_values'].append(value)
                
                # 檢查是否可能是標題
                if cell_info.get('row', 0) <= 2 and self._looks_like_header(value):
                    columns[col_letter]['has_header'] = True
        
        # 轉換 set 為 list 以便 JSON 序列化
        for col_info in columns.values():
            col_info['data_types'] = list(col_info['data_types'])
        
        return columns
    
    def _analyze_rows(self, cell_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析行資訊"""
        rows = {}
        
        for cell_ref, cell_info in cell_data.items():
            row_num = cell_info.get('row', 0)
            if row_num:
                if row_num not in rows:
                    rows[row_num] = {
                        'row': row_num,
                        'cell_count': 0,
                        'is_likely_header': False,
                        'is_empty_row': True,
                        'data_types': set()
                    }
                
                rows[row_num]['cell_count'] += 1
                rows[row_num]['is_empty_row'] = False
                rows[row_num]['data_types'].add(cell_info.get('data_type', 'str'))
                
                # 檢查是否可能是標題行
                value = cell_info.get('value', '')
                if self._looks_like_header(value):
                    rows[row_num]['is_likely_header'] = True
        
        # 轉換 set 為 list
        for row_info in rows.values():
            row_info['data_types'] = list(row_info['data_types'])
        
        return {str(k): v for k, v in rows.items()}  # 確保鍵是字串
    
    def _identify_headers_and_data(self, cell_data: Dict[str, Any]) -> tuple:
        """識別標題行和資料行"""
        headers = {}
        data_rows = {}
        
        # 按行分組
        rows_data = {}
        for cell_ref, cell_info in cell_data.items():
            row_num = cell_info.get('row', 0)
            if row_num not in rows_data:
                rows_data[row_num] = {}
            rows_data[row_num][cell_ref] = cell_info
        
        # 識別標題行（通常在前幾行，且包含描述性文字）
        for row_num, row_cells in rows_data.items():
            header_score = 0
            total_cells = len(row_cells)
            
            for cell_info in row_cells.values():
                value = cell_info.get('value', '')
                if self._looks_like_header(value):
                    header_score += 1
            
            # 如果超過一半的儲存格看起來像標題，則認為是標題行
            if total_cells > 0 and (header_score / total_cells) > 0.5:
                headers[row_num] = row_cells
            else:
                data_rows[row_num] = row_cells
        
        return headers, data_rows
    
    def _identify_key_fields(self, cell_data: Dict[str, Any]) -> Dict[str, str]:
        """識別關鍵欄位"""
        key_fields = {}
        
        # 關鍵欄位模式
        field_patterns = {
            'fill_date': ['填報日期', '填報時間', '報告日期'],
            'completion_date': ['完工日期', '完成日期', '結束日期'],
            'actual_cost': ['實際花費', '實際成本', '花費', '成本'],
            'responsible_person': ['工地負責人', '負責人', '填報人員', '報告人'],
            'report_date': ['報表日期', '統計日期', '日期']
        }
        
        for cell_ref, cell_info in cell_data.items():
            value = cell_info.get('value', '').strip()
            
            for field_key, patterns in field_patterns.items():
                for pattern in patterns:
                    if pattern in value:
                        key_fields[field_key] = cell_ref
                        break
        
        return key_fields
    
    def _map_field_positions(self, headers: Dict[int, Dict[str, Any]]) -> Dict[str, str]:
        """對應欄位位置"""
        field_positions = {}
        
        for row_num, row_cells in headers.items():
            for cell_ref, cell_info in row_cells.items():
                field_name = cell_info.get('value', '').strip()
                if field_name:
                    field_positions[field_name] = cell_ref
        
        return field_positions
    
    def _create_style_key(self, style_dict: Dict[str, Any]) -> str:
        """建立樣式鍵值"""
        # 創建一個基於樣式內容的唯一鍵
        import hashlib
        style_str = json.dumps(style_dict, sort_keys=True)
        return hashlib.md5(style_str.encode()).hexdigest()[:8]
    
    def _check_for_formulas(self, parsed_data: Dict[str, Any]) -> bool:
        """檢查是否包含公式"""
        for sheet in parsed_data.get('sheets', []):
            for cell_info in sheet.get('cell_data', {}).values():
                value = str(cell_info.get('value', ''))
                if value.startswith('='):
                    return True
        return False
    
    def _analyze_data_types(self, parsed_data: Dict[str, Any]) -> Dict[str, int]:
        """分析資料類型分布"""
        type_counts = {}
        
        for sheet in parsed_data.get('sheets', []):
            for cell_info in sheet.get('cell_data', {}).values():
                data_type = cell_info.get('data_type', 'str')
                type_counts[data_type] = type_counts.get(data_type, 0) + 1
        
        return type_counts
    
    def _detect_excel_version(self, parsed_data: Dict[str, Any]) -> str:
        """檢測 Excel 版本"""
        filename = parsed_data.get('filename', '')
        if filename.endswith('.xlsx'):
            return 'Excel 2007+'
        elif filename.endswith('.xls'):
            return 'Excel 97-2003'
        else:
            return 'Unknown'
    
    def _looks_like_header(self, value: str) -> bool:
        """判斷是否看起來像標題"""
        if not value or len(value.strip()) == 0:
            return False
        
        value = value.strip()
        
        # 標題通常包含這些特徵
        header_indicators = [
            '日期', '時間', '姓名', '名稱', '編號', '代碼',
            '金額', '數量', '單價', '總價', '費用', '成本',
            '地址', '電話', '郵件', '備註', '說明', '描述',
            '狀態', '類型', '分類', '等級', '優先級',
            '填報', '負責', '工地', '工程', '項目', '進度'
        ]
        
        # 檢查是否包含標題指示詞
        for indicator in header_indicators:
            if indicator in value:
                return True
        
        # 檢查是否為短文字且不是純數字
        if len(value) <= 15 and not value.isdigit():
            return True
        
        return False
    
    def _generate_snapshot_id(self) -> str:
        """生成快照 ID"""
        import uuid
        return str(uuid.uuid4())
    
    def save_snapshot(self, snapshot: Dict[str, Any]) -> str:
        """
        儲存快照到檔案
        
        Args:
            snapshot: 快照資料
            
        Returns:
            儲存的檔案路徑
        """
        import os
        from pathlib import Path
        
        # 建立快照目錄
        snapshots_dir = Path('snapshots')
        snapshots_dir.mkdir(exist_ok=True)
        
        # 生成檔案名稱
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"snapshot_{timestamp}_{snapshot['snapshot_id'][:8]}.json"
        filepath = snapshots_dir / filename
        
        # 儲存快照
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(snapshot, f, ensure_ascii=False, indent=2)
        
        return str(filepath)
    
    def load_snapshot(self, filepath: str) -> Dict[str, Any]:
        """
        載入快照檔案
        
        Args:
            filepath: 快照檔案路徑
            
        Returns:
            快照資料
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def compare_snapshots(self, snapshot1: Dict[str, Any], snapshot2: Dict[str, Any]) -> Dict[str, Any]:
        """
        比較兩個快照的差異
        
        Args:
            snapshot1: 第一個快照
            snapshot2: 第二個快照
            
        Returns:
            差異報告
        """
        comparison = {
            'comparison_id': self._generate_snapshot_id(),
            'compared_at': datetime.now().isoformat(),
            'snapshot1_id': snapshot1.get('snapshot_id'),
            'snapshot2_id': snapshot2.get('snapshot_id'),
            'differences': {
                'structure': [],
                'fields': [],
                'styles': []
            },
            'summary': {
                'total_differences': 0,
                'structure_changes': 0,
                'field_changes': 0,
                'style_changes': 0
            }
        }
        
        # 比較結構差異
        structure_diffs = self._compare_structure(
            snapshot1.get('structure', {}),
            snapshot2.get('structure', {})
        )
        comparison['differences']['structure'] = structure_diffs
        comparison['summary']['structure_changes'] = len(structure_diffs)
        
        # 比較欄位差異
        field_diffs = self._compare_fields(
            snapshot1.get('field_mapping', {}),
            snapshot2.get('field_mapping', {})
        )
        comparison['differences']['fields'] = field_diffs
        comparison['summary']['field_changes'] = len(field_diffs)
        
        # 比較樣式差異
        style_diffs = self._compare_styles(
            snapshot1.get('style_info', {}),
            snapshot2.get('style_info', {})
        )
        comparison['differences']['styles'] = style_diffs
        comparison['summary']['style_changes'] = len(style_diffs)
        
        comparison['summary']['total_differences'] = (
            comparison['summary']['structure_changes'] +
            comparison['summary']['field_changes'] +
            comparison['summary']['style_changes']
        )
        
        return comparison
    
    def _compare_structure(self, struct1: Dict[str, Any], struct2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """比較結構差異"""
        differences = []
        
        # 比較工作表數量
        sheets1 = struct1.get('sheets', [])
        sheets2 = struct2.get('sheets', [])
        
        if len(sheets1) != len(sheets2):
            differences.append({
                'type': 'sheet_count_change',
                'old_count': len(sheets1),
                'new_count': len(sheets2)
            })
        
        # 比較各工作表
        for i, (sheet1, sheet2) in enumerate(zip(sheets1, sheets2)):
            if sheet1.get('sheet_name') != sheet2.get('sheet_name'):
                differences.append({
                    'type': 'sheet_name_change',
                    'sheet_index': i,
                    'old_name': sheet1.get('sheet_name'),
                    'new_name': sheet2.get('sheet_name')
                })
            
            if sheet1.get('cell_count') != sheet2.get('cell_count'):
                differences.append({
                    'type': 'cell_count_change',
                    'sheet_name': sheet1.get('sheet_name'),
                    'old_count': sheet1.get('cell_count'),
                    'new_count': sheet2.get('cell_count')
                })
        
        return differences
    
    def _compare_fields(self, fields1: Dict[str, Any], fields2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """比較欄位差異"""
        differences = []
        
        positions1 = fields1.get('field_positions', {})
        positions2 = fields2.get('field_positions', {})
        
        # 檢查欄位位置變更
        for sheet_name in set(positions1.keys()) | set(positions2.keys()):
            sheet_pos1 = positions1.get(sheet_name, {})
            sheet_pos2 = positions2.get(sheet_name, {})
            
            for field_name in set(sheet_pos1.keys()) | set(sheet_pos2.keys()):
                pos1 = sheet_pos1.get(field_name)
                pos2 = sheet_pos2.get(field_name)
                
                if pos1 != pos2:
                    differences.append({
                        'type': 'field_position_change',
                        'sheet_name': sheet_name,
                        'field_name': field_name,
                        'old_position': pos1,
                        'new_position': pos2
                    })
        
        return differences
    
    def _compare_styles(self, styles1: Dict[str, Any], styles2: Dict[str, Any]) -> List[Dict[str, Any]]:
        """比較樣式差異"""
        differences = []
        
        # 比較字體樣式
        fonts1 = styles1.get('font_styles', {})
        fonts2 = styles2.get('font_styles', {})
        
        for sheet_name in set(fonts1.keys()) | set(fonts2.keys()):
            sheet_fonts1 = fonts1.get(sheet_name, {})
            sheet_fonts2 = fonts2.get(sheet_name, {})
            
            if sheet_fonts1 != sheet_fonts2:
                differences.append({
                    'type': 'font_style_change',
                    'sheet_name': sheet_name,
                    'old_styles': len(sheet_fonts1),
                    'new_styles': len(sheet_fonts2)
                })
        
        return differences