#!/usr/bin/env python3
"""
測試增強版 MCP Excel 系統
驗證資料庫到輸出的完整流程和自適應表格插入功能
"""

import os
import json
import asyncio
from datetime import datetime

# 測試用的示例資料
SAMPLE_DATA = {
    "header": {
        "report_id": "TEST_001",
        "report_type": "daily",
        "project_name": "海軍馬祖基地指揮部住辦大樓新建工程",
        "report_date": "2024-08-02",
        "reporter": "測試人員",
        "generated_at": datetime.now().isoformat()
    },
    "records": [
        {
            "date": "2024-08-02",
            "work_item": "基礎開挖",
            "progress": "80%",
            "workers": 15,
            "cost": 50000,
            "weather": "晴",
            "remarks": "進度正常"
        },
        {
            "date": "2024-08-02", 
            "work_item": "鋼筋綁紮",
            "progress": "60%",
            "workers": 8,
            "cost": 30000,
            "weather": "晴",
            "remarks": "材料充足"
        }
    ],
    "summary": {
        "總記錄數": 2,
        "總成本": 80000,
        "總人員": 23,
        "處理時間": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
}

SAMPLE_ORIGINAL_STRUCTURE = {
    "sheets": [
        {
            "name": "日報表",
            "rows": [
                {
                    "cells": [
                        {"value": "日期"},
                        {"value": "施工項目"},
                        {"value": "進度"},
                        {"value": "人員數"},
                        {"value": "費用"},
                        {"value": "天氣"},
                        {"value": "備註"}
                    ]
                }
            ]
        }
    ]
}

class SystemTester:
    """系統測試器"""
    
    def __init__(self):
        self.test_results = []
        self.base_path = "C:/dev/excel_report_converter"
        
    async def run_all_tests(self):
        """執行所有測試"""
        print("🚀 開始測試增強版 MCP Excel 系統\n")
        
        # 測試 1: 檢查檔案結構
        await self.test_file_structure()
        
        # 測試 2: 測試自適應表格插入器
        await self.test_adaptive_table_inserter()
        
        # 測試 3: 測試輸出處理器
        await self.test_output_processor()
        
        # 測試 4: 測試格式比較
        await self.test_format_comparison()
        
        # 測試 5: 測試完整流程
        await self.test_complete_workflow()
        
        # 顯示測試結果
        self.show_test_results()
    
    async def test_file_structure(self):
        """測試檔案結構"""
        print("📁 測試 1: 檢查檔案結構")
        
        required_files = [
            "src/template_engine/adaptive_table_inserter.py",
            "src/business_logic/output_processor.py", 
            "enhanced_mcp_excel_system.py",
            "src/database/database_manager.py",
            "src/input_layer/enhanced_excel_parser.py"
        ]
        
        missing_files = []
        for file_path in required_files:
            full_path = os.path.join(self.base_path, file_path)
            if not os.path.exists(full_path):
                missing_files.append(file_path)
        
        if missing_files:
            self.test_results.append({
                "test": "檔案結構檢查",
                "status": "❌ 失敗",
                "details": f"缺失檔案: {', '.join(missing_files)}"
            })
        else:
            self.test_results.append({
                "test": "檔案結構檢查", 
                "status": "✅ 通過",
                "details": "所有必要檔案都存在"
            })
        
        print(f"   結果: {self.test_results[-1]['status']}")
        print(f"   詳情: {self.test_results[-1]['details']}\n")
    
    async def test_adaptive_table_inserter(self):
        """測試自適應表格插入器"""
        print("🔧 測試 2: 自適應表格插入器")
        
        try:
            # 導入模組
            import sys
            sys.path.append(os.path.join(self.base_path, 'src'))
            
            from src.template_engine.adaptive_table_inserter import AdaptiveTableInserter
            from src.database.database_manager import DatabaseManager
            
            # 創建實例
            db_manager = DatabaseManager()
            inserter = AdaptiveTableInserter(db_manager)
            
            # 測試結構分析
            differences = inserter._analyze_structure_differences(
                SAMPLE_ORIGINAL_STRUCTURE,
                SAMPLE_ORIGINAL_STRUCTURE  # 相同結構應該沒有差異
            )
            
            if not differences['needs_adaptation']:
                self.test_results.append({
                    "test": "自適應表格插入器",
                    "status": "✅ 通過", 
                    "details": "結構分析功能正常"
                })
            else:
                self.test_results.append({
                    "test": "自適應表格插入器",
                    "status": "⚠️ 警告",
                    "details": "相同結構被誤判為需要適應"
                })
                
        except Exception as e:
            self.test_results.append({
                "test": "自適應表格插入器",
                "status": "❌ 失敗",
                "details": f"導入或執行錯誤: {str(e)}"
            })
        
        print(f"   結果: {self.test_results[-1]['status']}")
        print(f"   詳情: {self.test_results[-1]['details']}\n")
    
    async def test_output_processor(self):
        """測試輸出處理器"""
        print("⚙️ 測試 3: 輸出處理器")
        
        try:
            from src.business_logic.output_processor import OutputProcessor
            from src.database.database_manager import DatabaseManager
            
            db_manager = DatabaseManager()
            processor = OutputProcessor(db_manager)
            
            # 測試摘要計算
            summary = processor._calculate_summary(SAMPLE_DATA['records'])
            
            if summary and '總記錄數' in summary:
                self.test_results.append({
                    "test": "輸出處理器",
                    "status": "✅ 通過",
                    "details": f"摘要計算正常，總記錄數: {summary['總記錄數']}"
                })
            else:
                self.test_results.append({
                    "test": "輸出處理器", 
                    "status": "❌ 失敗",
                    "details": "摘要計算功能異常"
                })
                
        except Exception as e:
            self.test_results.append({
                "test": "輸出處理器",
                "status": "❌ 失敗", 
                "details": f"執行錯誤: {str(e)}"
            })
        
        print(f"   結果: {self.test_results[-1]['status']}")
        print(f"   詳情: {self.test_results[-1]['details']}\n")
    
    async def test_format_comparison(self):
        """測試格式比較"""
        print("🔍 測試 4: 格式比較功能")
        
        try:
            from src.template_engine.format_comparator import FormatComparator
            from src.database.database_manager import DatabaseManager
            
            db_manager = DatabaseManager()
            comparator = FormatComparator(db_manager)
            
            # 測試欄位提取
            fields = comparator._extract_input_fields(SAMPLE_ORIGINAL_STRUCTURE)
            
            if fields:
                self.test_results.append({
                    "test": "格式比較功能",
                    "status": "✅ 通過",
                    "details": f"成功提取 {len(fields)} 個欄位"
                })
            else:
                self.test_results.append({
                    "test": "格式比較功能",
                    "status": "⚠️ 警告", 
                    "details": "未能提取到欄位資訊"
                })
                
        except Exception as e:
            self.test_results.append({
                "test": "格式比較功能",
                "status": "❌ 失敗",
                "details": f"執行錯誤: {str(e)}"
            })
        
        print(f"   結果: {self.test_results[-1]['status']}")
        print(f"   詳情: {self.test_results[-1]['details']}\n")
    
    async def test_complete_workflow(self):
        """測試完整工作流程"""
        print("🔄 測試 5: 完整工作流程")
        
        try:
            # 創建測試檔案
            test_data_file = os.path.join(self.base_path, "test_data.json")
            test_structure_file = os.path.join(self.base_path, "test_structure.json")
            
            with open(test_data_file, 'w', encoding='utf-8') as f:
                json.dump(SAMPLE_DATA, f, ensure_ascii=False, indent=2)
            
            with open(test_structure_file, 'w', encoding='utf-8') as f:
                json.dump(SAMPLE_ORIGINAL_STRUCTURE, f, ensure_ascii=False, indent=2)
            
            # 檢查 MCP 系統檔案
            mcp_system_file = os.path.join(self.base_path, "enhanced_mcp_excel_system.py")
            
            if os.path.exists(mcp_system_file):
                with open(mcp_system_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # 檢查關鍵功能是否存在
                key_functions = [
                    "process_excel_with_adaptation",
                    "analyze_format_differences", 
                    "insert_adaptive_table",
                    "AdaptiveTableInserter",
                    "OutputProcessor"
                ]
                
                missing_functions = [func for func in key_functions if func not in content]
                
                if not missing_functions:
                    self.test_results.append({
                        "test": "完整工作流程",
                        "status": "✅ 通過",
                        "details": "MCP 系統包含所有必要功能"
                    })
                else:
                    self.test_results.append({
                        "test": "完整工作流程", 
                        "status": "⚠️ 警告",
                        "details": f"缺少功能: {', '.join(missing_functions)}"
                    })
            else:
                self.test_results.append({
                    "test": "完整工作流程",
                    "status": "❌ 失敗",
                    "details": "MCP 系統檔案不存在"
                })
            
            # 清理測試檔案
            for file_path in [test_data_file, test_structure_file]:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    
        except Exception as e:
            self.test_results.append({
                "test": "完整工作流程",
                "status": "❌ 失敗",
                "details": f"執行錯誤: {str(e)}"
            })
        
        print(f"   結果: {self.test_results[-1]['status']}")
        print(f"   詳情: {self.test_results[-1]['details']}\n")
    
    def show_test_results(self):
        """顯示測試結果"""
        print("=" * 60)
        print("📊 測試結果摘要")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if "✅" in result['status'])
        warned = sum(1 for result in self.test_results if "⚠️" in result['status'])
        failed = sum(1 for result in self.test_results if "❌" in result['status'])
        
        print(f"總測試數: {len(self.test_results)}")
        print(f"通過: {passed}")
        print(f"警告: {warned}")
        print(f"失敗: {failed}")
        print()
        
        for i, result in enumerate(self.test_results, 1):
            print(f"{i}. {result['test']}")
            print(f"   狀態: {result['status']}")
            print(f"   詳情: {result['details']}")
            print()
        
        # 總體評估
        if failed == 0:
            if warned == 0:
                print("🎉 所有測試通過！系統準備就緒。")
            else:
                print("⚠️ 測試基本通過，但有一些警告需要注意。")
        else:
            print("❌ 有測試失敗，需要修復問題後再次測試。")
        
        print("\n" + "=" * 60)

async def main():
    """主函數"""
    tester = SystemTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())