#!/usr/bin/env python3
"""
檢查/分析 Excel 文件腳本 (標準工具實現)
"""

import pandas as pd
import sys
from pathlib import Path

# 添加 MCP_Toolbox 到 Python 路徑
mcp_toolbox_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(mcp_toolbox_path))

from core.mcp_standard_tool import MCPStandardTool

class ExcelInspector(MCPStandardTool):
    """Excel Inspector，實現 MCP 標準工具接口"""

    def __init__(self, name: str = "Excel Inspector", description: str = "檢查/分析 Excel 文件", config: dict = None):
        """
        初始化工具。
        """
        super().__init__(name, description, config)
        print(f"[TOOL] {self.name} 已創建")

    def initialize(self) -> bool:
        """
        初始化工具。對於此工具，初始化總是成功。
        """
        if self.initialized:
            print(f"[TOOL] {self.name} 已經初始化")
            return True
            
        self.initialized = True
        print(f"[TOOL] {self.name} 初始化成功")
        return True

    def execute(self, task: str, params: dict = None) -> dict:
        """
        執行工具的主要功能：檢查/分析 Excel 文件。
        
        參數:
            task (str): 要執行的任務 (此工具忽略此參數)。
            params (dict, optional): 執行參數。
                - 'file_path' (str): Excel 文件路徑。
                - 'cell_address' (str): 要檢查的單元格地址 (例如 'B4')。
                
        返回:
            dict: 包含操作結果的字典。
        """
        if not self.initialized:
            return {"success": False, "error": "工具尚未初始化"}
            
        try:
            # 獲取文件路徑
            file_path_str = (params or {}).get('file_path')
            if not file_path_str:
                return {"success": False, "error": "缺少 file_path 參數"}
            
            file_path = Path(file_path_str)
            
            # 檢查文件是否存在
            if not file_path.exists():
                return {"success": False, "error": f"文件不存在: {file_path}"}
            
            # 讀取 Excel 文件
            try:
                df = pd.read_excel(file_path, header=None)
                print(f"[TOOL] 成功讀取 Excel 文件: {file_path}")
            except Exception as e:
                return {"success": False, "error": f"讀取 Excel 文件時發生錯誤: {e}"}
            
            # 檢查特定單元格
            cell_address = (params or {}).get('cell_address')
            if cell_address:
                try:
                    # 將 Excel 單元格地址 (如 'B4') 轉換為 pandas 的行列索引
                    col_letter = ''.join(filter(str.isalpha, cell_address.upper()))
                    row_number = int(''.join(filter(str.isdigit, cell_address))) - 1  # Excel 行號從 1 開始，pandas 從 0 開始
                    
                    # 將列字母轉換為列索引 (A=0, B=1, ...)
                    col_index = 0
                    for char in col_letter:
                        col_index = col_index * 26 + (ord(char) - ord('A') + 1) - 1
                    
                    # 獲取單元格值
                    cell_value = df.iloc[row_number, col_index]
                    print(f"[TOOL] 單元格 {cell_address} ({col_letter}{row_number+1}) 的值: {cell_value}")
                    print(f"[TOOL] 值的類型: {type(cell_value)}")
                    
                    return {
                        "success": True,
                        "data": {
                            "file_path": str(file_path),
                            "cell_address": cell_address,
                            "cell_value": str(cell_value),
                            "cell_type": str(type(cell_value)),
                            "full_dataframe_shape": df.shape
                        }
                    }
                except Exception as e:
                    return {"success": False, "error": f"解析單元格地址時發生錯誤: {e}"}
            else:
                # 如果沒有指定單元格，則返回 DataFrame 的基本信息
                print(f"[TOOL] DataFrame 形狀: {df.shape}")
                print(f"[TOOL] DataFrame 列數: {len(df.columns)}")
                print(f"[TOOL] DataFrame 行數: {len(df)}")
                
                # 顯示前幾行
                print("[TOOL] DataFrame 前 5 行:")
                print(df.head())
                
                return {
                    "success": True,
                    "data": {
                        "file_path": str(file_path),
                        "shape": df.shape,
                        "columns": len(df.columns),
                        "rows": len(df),
                        "head_preview": df.head().to_dict(orient='records') if not df.empty else []
                    }
                }
                
        except Exception as e:
            error_msg = f"檢查/分析 Excel 文件時發生錯誤: {e}"
            print(f"[TOOL] {error_msg}")
            return {"success": False, "error": error_msg}

    def cleanup(self) -> bool:
        """
        清理工具資源。
        """
        self.initialized = False
        print(f"[TOOL] {self.name} 資源已清理")
        return True

# 為了兼容性，創建一個全局實例 (可選)
excel_inspector = ExcelInspector()

# 測試入口點
if __name__ == "__main__":
    # 僅用於獨立測試此模組
    inspector = ExcelInspector()
    if inspector.initialize():
        # 測試讀取特定單元格
        result = inspector.execute("", {
            "file_path": "excel_report_converter/tests/test_data/single_construction_daily.xlsx",
            "cell_address": "B4"
        })
        print("測試結果 (特定單元格):", result)
        
        # 測試讀取整個文件信息
        result = inspector.execute("", {
            "file_path": "excel_report_converter/tests/test_data/single_construction_daily.xlsx"
        })
        print("\n測試結果 (文件信息):", result)
    else:
        print("工具初始化失敗")