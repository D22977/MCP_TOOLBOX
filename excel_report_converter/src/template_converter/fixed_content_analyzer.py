#!/usr/bin/env python3
"""
固定內容分析器 - 簡化版
"""

from .data_models import ContentAnalysis

class FixedContentAnalyzer:
    def __init__(self):
        pass
    
    def analyze_content_structure(self, file_path: str) -> ContentAnalysis:
        return ContentAnalysis()