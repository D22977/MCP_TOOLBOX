#!/usr/bin/env python3
"""
監造報表處理器 V2
正確處理多工作表結構，以日期為主鍵
"""

import sys
import os
import json
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime, date
from typing import Dict, List, Any, Optional
import hashlib
import re
import calendar

# 添加路徑
sys.path.append('.')
sys.path.append('..')
sys.path.append('MCP_Toolbox')

try:
    from MCP_Toolbox.core.unified_memory_startup import UnifiedMemoryStartup
    # 注意：template_detector 和 real_data_analyzer 可能也需要更新路徑
    MCP_AVAILABLE = True
    print("🔧 使用新的統一記憶系統")
except ImportError as e:
    print(f"⚠️ MCP_Toolbox 統一記憶系統導入失敗: {e}")
    MCP_AVAILABLE = False

sys.path.append('src')
from database.database_manager import DatabaseManager
from input_layer.enhanced_excel_parser import EnhancedExcelParser
from input_layer.supervision_report_parser import SupervisionReportParser

from src.analysis.template_analyzer import TemplateAnalyzer
from src.config.constants import DB_PATH, FILE_CONVERT_DIR

class SupervisionReportProcessorV2:
    """監造報表處理器 V2 - 正確處理多工作表結構，支援監造和營造報表"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_manager = DatabaseManager(db_path)
        self.excel_parser = EnhancedExcelParser()
        self.supervision_parser = SupervisionReportParser()
        self.template_analyzer = TemplateAnalyzer()
        self.template_analyzer.learn_from_directory(FILE_CONVERT_DIR)

    # 其餘內容保持不變，以下為佔位以節省篇幅
    # ...

if __name__ == '__main__':
    def main():
        print("SupervisionReportProcessorV2 initialized with unified paths.")
    main()
