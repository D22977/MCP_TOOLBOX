#!/usr/bin/env python3
"""
AI接手標準檢查流程 - 完整版
解決AI接手時遺漏最新更新的問題
重點：檔案時間戳記是真相來源，文檔記錄可能滯後
"""

import os
import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

class StandardUpdateChecker:
    def __init__(self):
        self.project_root = Path(".")
        self.critical_files = [
            "handover/HANDOVER_MEMORY.md",
            "handover/NEXT_STEPS.md", 
            "handover/HANDOVER_STATUS.json",
            "PROJECT_PROGRESS_LOG.md",
            "src/input_layer/enhanced_excel_parser.py",
            "src/database/database_manager.py",
            "excel_reports.db",
            "load_memory.py",
            "AI_HANDOVER_CONSTITUTION.md"
        ]
        
    def check_file_timestamps(self, hours_back=48):
        """檢查檔案時間戳記 - 最重要的檢查"""
        print(f"🕐 檢查最近 {hours_back} 小時內的檔案更新 (檔案時間戳記)")
        print("=" * 60)
        
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        recent_files = []
        
        # 遍歷所有檔案檢查修改時間
        for file_path in self.project_root.rglob("*"):
            if file_path.is_file() and not self._should_ignore_file(file_path):
                try:
                    mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if mtime > cutoff_time:
                        recent_files.append({
                            'path': str(file_path),
                            'modified': mtime,
                            'size': file_path.stat().st_size,
                            'is_critical': str(file_path) in self.critical_files
                        })
                except (OSError, ValueError):
                    continue
        
        # 按修改時間排序
        recent_files.sort(key=lambda x: x['modified'], reverse=True)
        
        if recent_files:
            print(f"📊 發現 {len(recent_files)} 個最近更新的檔案:")
            
            # 先顯示關鍵檔案
            critical_updates = [f for f in recent_files if f['is_critical']]
            if critical_updates:
                print(f"\n🚨 關鍵檔案更新 ({len(critical_updates)} 個):")
                for file_info in critical_updates:
                    print(f"  ⭐ {file_info['path']}")
                    print(f"     修改時間: {file_info['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"     檔案大小: {file_info['size']} bytes")
            
            # 顯示其他最近更新的檔案
            other_updates = [f for f in recent_files if not f['is_critical']][:15]
            if other_updates:
                print(f"\n📁 其他最近更新檔案 (前15個):")
                for file_info in other_updates:
                    print(f"  📄 {file_info['path']}")
                    print(f"     修改時間: {file_info['modified'].strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print(f"⚠️ 沒有發現最近 {hours_back} 小時內的檔案更新")
        
        return recent_files
    
    def _should_ignore_file(self, file_path):
        """判斷是否應該忽略的檔案"""
        ignore_patterns = [
            '__pycache__',
            '.git',
            '.pyc',
            'node_modules',
            '.log'
        ]
        path_str = str(file_path)
        return any(pattern in path_str for pattern in ignore_patterns)
    
    def check_critical_files_status(self):
        """檢查關鍵檔案狀態"""
        print(f"\n🔑 關鍵檔案更新狀態檢查:")
        print("=" * 50)
        
        for file_path in self.critical_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                mtime = datetime.fromtimestamp(full_path.stat().st_mtime)
                mtime_str = mtime.strftime("%Y-%m-%d %H:%M:%S")
                
                # 判斷是否為最近更新
                hours_ago = (datetime.now() - mtime).total_seconds() / 3600
                if hours_ago < 24:
                    status = f"🔥 最近更新 ({hours_ago:.1f}小時前)"
                elif hours_ago < 48:
                    status = f"🟡 較新 ({hours_ago:.1f}小時前)"
                else:
                    status = f"⚪ 較舊 ({hours_ago/24:.1f}天前)"
                
                print(f"  ✅ {file_path}")
                print(f"     時間: {mtime_str} - {status}")
            else:
                print(f"  ❌ {file_path}: 檔案不存在")
    
    def check_git_status(self):
        """檢查Git狀態"""
        print(f"\n📝 Git狀態檢查:")
        print("=" * 40)
        
        try:
            # 檢查最近提交
            result = subprocess.run(
                ['git', 'log', '--oneline', '-5'], 
                capture_output=True, 
                text=True, 
                cwd=self.project_root
            )
            if result.returncode == 0:
                print("最近的Git提交:")
                for line in result.stdout.strip().split('\n')[:3]:
                    if line.strip():
                        print(f"  📝 {line}")
            
            # 檢查未提交的變更
            result = subprocess.run(
                ['git', 'status', '--porcelain'], 
                capture_output=True, 
                text=True, 
                cwd=self.project_root
            )
            if result.returncode == 0 and result.stdout.strip():
                print("\n未提交的變更:")
                for line in result.stdout.strip().split('\n')[:10]:
                    if line.strip():
                        print(f"  🔄 {line}")
            else:
                print("  ✅ 沒有未提交的變更")
                
        except FileNotFoundError:
            print("  ⚠️ Git未安裝或不是Git倉庫")
        except Exception as e:
            print(f"  ❌ Git檢查失敗: {e}")
    
    def compare_documented_vs_actual_time(self):
        """比較文檔記錄時間與實際檔案時間"""
        print(f"\n🔍 文檔記錄 vs 實際檔案時間比較:")
        print("=" * 50)
        
        progress_file = self.project_root / "PROJECT_PROGRESS_LOG.md"
        if progress_file.exists():
            try:
                with open(progress_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 查找最後記錄的時間
                import re
                time_patterns = re.findall(r'2025-\d{2}-\d{2}[T\s]\d{2}:\d{2}', content)
                if time_patterns:
                    last_documented = time_patterns[-1]
                    print(f"📝 文檔中最後記錄時間: {last_documented}")
                    
                    # 檔案實際修改時間
                    file_mtime = datetime.fromtimestamp(progress_file.stat().st_mtime)
                    print(f"📁 檔案實際修改時間: {file_mtime.strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    # 比較時間差
                    time_diff = abs((file_mtime - datetime.fromisoformat(last_documented.replace('T', ' '))).total_seconds())
                    if time_diff > 300:  # 5分鐘以上差異
                        print(f"⚠️ 發現時間不一致！差異: {time_diff/60:.1f} 分鐘")
                        print("   可能有未記錄的更新")
                        return True
                    else:
                        print("✅ 時間記錄一致")
                else:
                    print("⚠️ 文檔中沒有找到時間記錄")
            except Exception as e:
                print(f"❌ 比較失敗: {e}")
        else:
            print("⚠️ PROJECT_PROGRESS_LOG.md 不存在")
        
        return False
    
    def generate_handover_summary(self, recent_files):
        """生成交接摘要"""
        print(f"\n📋 生成交接摘要:")
        print("=" * 40)
        
        summary = {
            'check_time': datetime.now().isoformat(),
            'total_recent_files': len(recent_files),
            'critical_updates': len([f for f in recent_files if f.get('is_critical', False)]),
            'most_recent_update': recent_files[0]['modified'].isoformat() if recent_files else None,
            'files_summary': [
                {
                    'path': f['path'],
                    'modified': f['modified'].isoformat(),
                    'is_critical': f.get('is_critical', False)
                } for f in recent_files[:20]
            ]
        }
        
        # 保存摘要
        summary_file = self.project_root / "handover" / "RECENT_UPDATES_SUMMARY.json"
        try:
            summary_file.parent.mkdir(exist_ok=True)
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            print(f"💾 交接摘要已保存: {summary_file}")
        except Exception as e:
            print(f"❌ 保存摘要失敗: {e}")
        
        return summary

    def run_comprehensive_check(self):
        """執行全面的標準檢查流程"""
        print("🚀 AI接手標準檢查流程 - 完整版")
        print("=" * 60)
        print("重點：檔案時間戳記是真相來源，文檔記錄可能滯後")
        print("=" * 60)
        
        # 步驟1: 檢查檔案時間戳記 (最重要)
        recent_files = self.check_file_timestamps(48)
        
        # 步驟2: 檢查關鍵檔案狀態
        self.check_critical_files_status()
        
        # 步驟3: 檢查Git狀態
        self.check_git_status()
        
        # 步驟4: 比較文檔記錄與實際時間
        time_inconsistency = self.compare_documented_vs_actual_time()
        
        # 步驟5: 生成交接摘要
        summary = self.generate_handover_summary(recent_files)
        
        # 步驟6: 提供AI接手建議
        self.provide_handover_recommendations(recent_files, time_inconsistency)
        
        return {
            'recent_files': recent_files,
            'time_inconsistency': time_inconsistency,
            'summary': summary
        }
    
    def provide_handover_recommendations(self, recent_files, time_inconsistency):
        """提供AI接手建議"""
        print(f"\n💡 AI接手建議:")
        print("=" * 40)
        
        critical_updates = [f for f in recent_files if f.get('is_critical', False)]
        
        if critical_updates:
            print("🚨 發現關鍵檔案更新，建議立即檢查:")
            for file_info in critical_updates[:5]:
                hours_ago = (datetime.now() - file_info['modified']).total_seconds() / 3600
                print(f"  ⭐ {file_info['path']} ({hours_ago:.1f}小時前)")
        
        if time_inconsistency:
            print("⚠️ 發現文檔記錄與檔案時間不一致")
            print("  建議: 檢查是否有未記錄的重要更新")
        
        if len(recent_files) == 0:
            print("✅ 沒有最近更新，系統狀態穩定")
        elif len(recent_files) > 20:
            print(f"📊 發現大量更新 ({len(recent_files)} 個檔案)")
            print("  建議: 重點關注關鍵檔案，其他檔案可後續檢查")
        
        print(f"\n🎯 建議的下一步行動:")
        print("  1. 檢查關鍵檔案的具體更新內容")
        print("  2. 讀取 handover/HANDOVER_MEMORY.md")
        print("  3. 檢查 handover/NEXT_STEPS.md")
        print("  4. 確認資料庫狀態 (excel_reports.db)")
        print("  5. 更新交接記憶和文檔")

def check_recent_updates(days_back=2):
    """向後相容的函數"""
    checker = StandardUpdateChecker()
    return checker.check_file_timestamps(days_back * 24)

def check_content_updates(days_back=2):
    """向後相容：檢查內容中的日期更新"""
    print(f"\n📝 檢查內容中的最近日期記錄 (輔助功能)")
    print("=" * 50)
    print("⚠️ 注意: 此功能為輔助，主要依據檔案時間戳記")
    
    # 搜尋最近日期的內容
    recent_dates = []
    for i in range(days_back + 1):
        date_to_check = datetime.now() - timedelta(days=i)
        date_str = date_to_check.strftime("2025-08-%d")
        recent_dates.append(date_str)
    
    for date_str in recent_dates:
        print(f"🔍 可搜尋日期: {date_str}")

def main():
    """主檢查流程"""
    checker = StandardUpdateChecker()
    results = checker.run_comprehensive_check()
    
    print(f"\n📊 檢查完成摘要:")
    print(f"  最近檔案: {len(results['recent_files'])} 個")
    print(f"  時間不一致: {'是' if results['time_inconsistency'] else '否'}")
    print(f"  關鍵更新: {len([f for f in results['recent_files'] if f.get('is_critical', False)])} 個")
    
    print(f"\n✅ 標準檢查流程完成")
    print("💡 重要提醒: 檔案時間戳記是真相來源，優先信任檔案系統時間")

if __name__ == '__main__':
    main()