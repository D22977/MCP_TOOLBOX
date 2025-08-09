#!/usr/bin/env python3
"""
資料結構分析工具 - 評估是否需要重新建構
遵循"不要重複造輪子"原則
"""

import sqlite3
from pathlib import Path
from datetime import datetime
import json

class DataStructureAnalyzer:
    def __init__(self):
        self.db_path = Path("excel_reports.db")
        self.analysis_results = {}
    
    def analyze_current_structure(self):
        """分析現有資料結構"""
        print("🔍 分析現有資料結構...")
        
        if not self.db_path.exists():
            print("❌ 資料庫不存在")
            return False
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 獲取所有表格資訊
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [table[0] for table in cursor.fetchall()]
            
            self.analysis_results["total_tables"] = len(tables)
            self.analysis_results["tables"] = {}
            
            for table in tables:
                table_info = self._analyze_table(cursor, table)
                self.analysis_results["tables"][table] = table_info
            
            conn.close()
            return True
            
        except Exception as e:
            print(f"❌ 分析失敗: {e}")
            return False
    
    def _analyze_table(self, cursor, table_name):
        """分析單個資料表"""
        try:
            # 獲取表格結構
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            # 獲取資料量
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            # 獲取外鍵資訊
            cursor.execute(f"PRAGMA foreign_key_list({table_name})")
            foreign_keys = cursor.fetchall()
            
            return {
                "row_count": row_count,
                "column_count": len(columns),
                "columns": [{"name": col[1], "type": col[2], "not_null": col[3]} for col in columns],
                "foreign_keys": len(foreign_keys),
                "has_data": row_count > 0
            }
        except Exception as e:
            return {"error": str(e)}
    
    def identify_structure_issues(self):
        """識別結構問題"""
        print("\n🔍 識別結構問題...")
        
        issues = []
        recommendations = []
        
        # 檢查空表格
        empty_tables = []
        for table_name, info in self.analysis_results["tables"].items():
            if info.get("row_count", 0) == 0:
                empty_tables.append(table_name)
        
        if empty_tables:
            issues.append(f"發現 {len(empty_tables)} 個空表格: {', '.join(empty_tables)}")
            recommendations.append("考慮移除或合併空表格")
        
        # 檢查資料分布
        data_tables = []
        for table_name, info in self.analysis_results["tables"].items():
            if info.get("row_count", 0) > 0:
                data_tables.append((table_name, info["row_count"]))
        
        data_tables.sort(key=lambda x: x[1], reverse=True)
        
        print(f"📊 資料分布 (前5名):")
        for table_name, count in data_tables[:5]:
            print(f"   - {table_name}: {count} 筆")
        
        # 檢查關聯性
        tables_with_fk = []
        for table_name, info in self.analysis_results["tables"].items():
            if info.get("foreign_keys", 0) > 0:
                tables_with_fk.append(table_name)
        
        if len(tables_with_fk) < len(data_tables) // 2:
            issues.append("外鍵關聯性不足，可能影響資料完整性")
            recommendations.append("建立適當的外鍵約束")
        
        return issues, recommendations
    
    def evaluate_restructure_necessity(self):
        """評估是否需要重新建構"""
        print("\n🎯 評估重新建構必要性...")
        
        issues, recommendations = self.identify_structure_issues()
        
        # 評估標準
        total_tables = self.analysis_results["total_tables"]
        empty_tables = sum(1 for info in self.analysis_results["tables"].values() 
                          if info.get("row_count", 0) == 0)
        
        data_concentration = 0
        total_rows = sum(info.get("row_count", 0) for info in self.analysis_results["tables"].values())
        
        if total_rows > 0:
            # 檢查資料是否過度集中在少數表格
            top_3_tables = sorted(
                [(name, info.get("row_count", 0)) for name, info in self.analysis_results["tables"].items()],
                key=lambda x: x[1], reverse=True
            )[:3]
            
            top_3_rows = sum(count for _, count in top_3_tables)
            data_concentration = (top_3_rows / total_rows) * 100
        
        print(f"📈 結構評估:")
        print(f"   - 總表格數: {total_tables}")
        print(f"   - 空表格數: {empty_tables} ({empty_tables/total_tables*100:.1f}%)")
        print(f"   - 總資料筆數: {total_rows}")
        print(f"   - 前3表資料集中度: {data_concentration:.1f}%")
        
        # 決策邏輯
        restructure_score = 0
        
        if empty_tables / total_tables > 0.3:  # 超過30%空表格
            restructure_score += 2
            
        if data_concentration > 80:  # 資料過度集中
            restructure_score += 2
            
        if len(issues) > 3:  # 問題過多
            restructure_score += 1
        
        print(f"\n🎯 重新建構評分: {restructure_score}/5")
        
        if restructure_score >= 3:
            recommendation = "建議重新建構"
            reason = "結構問題較多，重新建構可提升效率"
        elif restructure_score >= 1:
            recommendation = "考慮部分重構"
            reason = "存在一些問題，可考慮優化現有結構"
        else:
            recommendation = "維持現有結構"
            reason = "現有結構基本合理，建議擴展而非重建"
        
        return {
            "recommendation": recommendation,
            "reason": reason,
            "score": restructure_score,
            "issues": issues,
            "recommendations": recommendations
        }
    
    def propose_optimization_plan(self):
        """提出優化方案"""
        evaluation = self.evaluate_restructure_necessity()
        
        print(f"\n💡 優化建議: {evaluation['recommendation']}")
        print(f"理由: {evaluation['reason']}")
        
        if evaluation["issues"]:
            print(f"\n⚠️ 發現的問題:")
            for issue in evaluation["issues"]:
                print(f"   - {issue}")
        
        if evaluation["recommendations"]:
            print(f"\n✅ 建議措施:")
            for rec in evaluation["recommendations"]:
                print(f"   - {rec}")
        
        # 根據評估結果提出具體方案
        if evaluation["score"] >= 3:
            self._propose_restructure_plan()
        elif evaluation["score"] >= 1:
            self._propose_optimization_plan()
        else:
            self._propose_extension_plan()
    
    def _propose_restructure_plan(self):
        """提出重新建構方案"""
        print(f"\n🔄 重新建構方案:")
        print("1. 備份現有資料")
        print("2. 設計新的正規化結構")
        print("3. 建立資料遷移腳本")
        print("4. 逐步遷移資料")
        print("5. 驗證資料完整性")
        print("6. 更新相關程式碼")
    
    def _propose_optimization_plan(self):
        """提出優化方案"""
        print(f"\n⚡ 結構優化方案:")
        print("1. 清理空表格")
        print("2. 建立缺失的外鍵約束")
        print("3. 優化資料分布")
        print("4. 建立索引提升效能")
        print("5. 標準化欄位命名")
    
    def _propose_extension_plan(self):
        """提出擴展方案"""
        print(f"\n📈 結構擴展方案:")
        print("1. 基於現有結構添加新功能")
        print("2. 建立視圖簡化複雜查詢")
        print("3. 添加必要的索引")
        print("4. 建立資料驗證規則")
        print("5. 優化查詢效能")
    
    def save_analysis_report(self):
        """保存分析報告"""
        report = {
            "analysis_date": datetime.now().isoformat(),
            "database_path": str(self.db_path),
            "analysis_results": self.analysis_results,
            "evaluation": self.evaluate_restructure_necessity()
        }
        
        report_file = Path("data_structure_analysis_report.json")
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📄 分析報告已保存: {report_file}")

def main():
    print("🔍 資料結構分析 - 遵循'不要重複造輪子'原則")
    print("=" * 60)
    
    analyzer = DataStructureAnalyzer()
    
    # 1. 分析現有結構
    if not analyzer.analyze_current_structure():
        return
    
    # 2. 識別問題
    analyzer.identify_structure_issues()
    
    # 3. 評估重構必要性
    analyzer.propose_optimization_plan()
    
    # 4. 保存分析報告
    analyzer.save_analysis_report()
    
    print("\n" + "=" * 60)
    print("💡 結論: 請根據分析結果決定是否需要重新建構資料結構")

if __name__ == "__main__":
    main()