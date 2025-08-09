"""
檔案類型識別器
根據檔名規則和內容特徵自動識別報表類型
"""

import os
import hashlib
import re
from typing import Dict, Any, Optional
from pathlib import Path


class FileTypeIdentifier:
    """檔案類型識別器"""
    
    def __init__(self):
        # 檔案類型識別規則
        self.type_patterns = {
            'daily': [
                r'.*_write\.xlsx?$',  # 檔名包含 _write.xlsx
                r'.*日報.*\.xlsx?$',   # 檔名包含「日報」
                r'.*daily.*\.xlsx?$'   # 檔名包含 daily
            ],
            'weekly': [
                r'.*週.*\.xlsx?$',     # 檔名包含「週」
                r'.*week.*\.xlsx?$',   # 檔名包含 week
                r'.*weekly.*\.xlsx?$'  # 檔名包含 weekly
            ],
            'monthly': [
                r'.*月.*\.xlsx?$',     # 檔名包含「月」
                r'.*month.*\.xlsx?$',  # 檔名包含 month
                r'.*monthly.*\.xlsx?$' # 檔名包含 monthly
            ]
        }
        
        # 內容特徵關鍵字
        self.content_keywords = {
            'daily': ['日報表', '每日', '工作日', '日期'],
            'weekly': ['週報表', '本週', '週次', '週統計'],
            'monthly': ['月報表', '本月', '月份', '月統計']
        }
    
    def identify_report_type(self, filename: str, content_hints: Optional[Dict[str, Any]] = None) -> str:
        """
        識別報表類型
        
        Args:
            filename: 檔案名稱
            content_hints: 檔案內容提示（可選）
            
        Returns:
            報表類型: 'daily', 'weekly', 'monthly', 'unknown'
        """
        filename_lower = filename.lower()
        
        # 1. 基於檔名的識別（優先級最高）
        for report_type, patterns in self.type_patterns.items():
            for pattern in patterns:
                if re.match(pattern, filename_lower):
                    return report_type
        
        # 2. 基於內容的識別（如果提供了內容提示）
        if content_hints:
            content_type = self._identify_by_content(content_hints)
            if content_type != 'unknown':
                return content_type
        
        return 'unknown'
    
    def calculate_file_hash(self, filepath: str) -> str:
        """
        計算檔案雜湊值
        
        Args:
            filepath: 檔案路徑
            
        Returns:
            MD5 雜湊值
        """
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            raise Exception(f"計算檔案雜湊失敗: {str(e)}")
    
    def handle_duplicate_file(self, filepath: str, base_dir: str = None) -> str:
        """
        處理重複檔案，生成新的檔案名稱
        
        Args:
            filepath: 原始檔案路徑
            base_dir: 基礎目錄（可選）
            
        Returns:
            新的檔案路徑
        """
        if base_dir:
            filepath = os.path.join(base_dir, os.path.basename(filepath))
        
        if not os.path.exists(filepath):
            return filepath
        
        # 分離檔名和副檔名
        file_path = Path(filepath)
        name_without_ext = file_path.stem
        extension = file_path.suffix
        directory = file_path.parent
        
        # 尋找可用的檔案名稱
        counter = 1
        while True:
            new_name = f"{name_without_ext}_{counter:03d}{extension}"
            new_filepath = directory / new_name
            
            if not new_filepath.exists():
                return str(new_filepath)
            
            counter += 1
            
            # 防止無限循環
            if counter > 999:
                raise Exception("無法生成唯一檔案名稱")
    
    def validate_file_format(self, filepath: str) -> Dict[str, Any]:
        """
        驗證檔案格式
        
        Args:
            filepath: 檔案路徑
            
        Returns:
            驗證結果字典
        """
        result = {
            'is_valid': False,
            'file_type': None,
            'file_size': 0,
            'error_message': None
        }
        
        try:
            # 檢查檔案是否存在
            if not os.path.exists(filepath):
                result['error_message'] = "檔案不存在"
                return result
            
            # 檢查檔案大小
            file_size = os.path.getsize(filepath)
            result['file_size'] = file_size
            
            if file_size == 0:
                result['error_message'] = "檔案為空"
                return result
            
            # 檢查檔案副檔名
            file_ext = os.path.splitext(filepath)[1].lower()
            if file_ext not in ['.xlsx', '.xls']:
                result['error_message'] = f"不支援的檔案格式: {file_ext}"
                return result
            
            result['file_type'] = file_ext
            result['is_valid'] = True
            
        except Exception as e:
            result['error_message'] = f"檔案驗證失敗: {str(e)}"
        
        return result
    
    def get_file_metadata(self, filepath: str) -> Dict[str, Any]:
        """
        獲取檔案元資料
        
        Args:
            filepath: 檔案路徑
            
        Returns:
            檔案元資料字典
        """
        try:
            stat = os.stat(filepath)
            
            return {
                'filename': os.path.basename(filepath),
                'filepath': os.path.abspath(filepath),
                'file_size': stat.st_size,
                'created_time': stat.st_ctime,
                'modified_time': stat.st_mtime,
                'file_hash': self.calculate_file_hash(filepath),
                'file_extension': os.path.splitext(filepath)[1].lower()
            }
            
        except Exception as e:
            raise Exception(f"獲取檔案元資料失敗: {str(e)}")
    
    def _identify_by_content(self, content_hints: Dict[str, Any]) -> str:
        """
        基於內容識別報表類型
        
        Args:
            content_hints: 內容提示字典
            
        Returns:
            報表類型
        """
        # 檢查工作表名稱
        sheet_names = content_hints.get('sheet_names', [])
        for sheet_name in sheet_names:
            sheet_name_lower = sheet_name.lower()
            
            for report_type, keywords in self.content_keywords.items():
                for keyword in keywords:
                    if keyword in sheet_name or keyword.lower() in sheet_name_lower:
                        return report_type
        
        # 檢查儲存格內容
        cell_contents = content_hints.get('cell_contents', [])
        type_scores = {'daily': 0, 'weekly': 0, 'monthly': 0}
        
        for content in cell_contents:
            content_lower = content.lower()
            
            for report_type, keywords in self.content_keywords.items():
                for keyword in keywords:
                    if keyword in content or keyword.lower() in content_lower:
                        type_scores[report_type] += 1
        
        # 返回得分最高的類型
        if max(type_scores.values()) > 0:
            return max(type_scores, key=type_scores.get)
        
        return 'unknown'
    
    def batch_identify_files(self, directory: str, recursive: bool = False) -> Dict[str, Dict[str, Any]]:
        """
        批次識別目錄中的檔案
        
        Args:
            directory: 目錄路徑
            recursive: 是否遞迴搜尋子目錄
            
        Returns:
            檔案識別結果字典
        """
        results = {}
        
        try:
            if recursive:
                pattern = "**/*.xlsx"
                files = list(Path(directory).glob(pattern)) + list(Path(directory).glob("**/*.xls"))
            else:
                pattern = "*.xlsx"
                files = list(Path(directory).glob(pattern)) + list(Path(directory).glob("*.xls"))
            
            for filepath in files:
                try:
                    filename = filepath.name
                    report_type = self.identify_report_type(filename)
                    validation = self.validate_file_format(str(filepath))
                    metadata = self.get_file_metadata(str(filepath))
                    
                    results[str(filepath)] = {
                        'report_type': report_type,
                        'validation': validation,
                        'metadata': metadata
                    }
                    
                except Exception as e:
                    results[str(filepath)] = {
                        'error': f"處理檔案失敗: {str(e)}"
                    }
        
        except Exception as e:
            raise Exception(f"批次識別失敗: {str(e)}")
        
        return results