#!/usr/bin/env python3
"""
記憶清理工具
用於清理已完成的記憶項目，保持記憶系統高效運行
"""

import sys
import os
import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

# 添加 MCP_Toolbox 路徑
sys.path.append('MCP_Toolbox')
sys.path.append('excel_report_converter/MCP_Toolbox')

try:
    from systems.mcp_memory_system import get_mcp_memory_system
    MCP_MEMORY_AVAILABLE = True
except ImportError:
    MCP_MEMORY_AVAILABLE = False
    print("⚠️ MCP 記憶系統不可用")


class MemoryCleanupTool:
    """記憶清理工具"""
    
    def __init__(self):
        self.tool_name = "Memory Cleanup Tool"
        self.version = "1.0.0"
        
        if MCP_MEMORY_AVAILABLE:
            self.memory_system = get_mcp_memory_system()
            print(f"🧹 {self.tool_name} v{self.version} 已啟動")
        else:
            self.memory_system = None
            print(f"❌ 記憶系統不可用，無法執行清理")
    
    def analyze_memories(self, user_id: str = "mcp_system") -> Dict[str, Any]:
        """分析記憶狀態"""
        if not self.memory_system:
            return {"error": "記憶系統不可用"}
        
        try:
            all_memories = self.memory_system.get_all_memories(user_id)
            
            analysis = {
                "total_memories": len(all_memories),
                "completed_memories": [],
                "active_memories": [],
                "old_memories": [],
                "memory_types": {},
                "cleanup_candidates": []
            }
            
            current_time = datetime.now()
            
            for memory in all_memories:
                # 分析記憶類型
                memory_type = memory.get("metadata", {}).get("type", "unknown")
                if memory_type not in analysis["memory_types"]:
                    analysis["memory_types"][memory_type] = 0
                analysis["memory_types"][memory_type] += 1
                
                # 檢查是否為已完成記憶
                content = memory.get("content", "").lower()
                if self._is_completed_memory(content):
                    analysis["completed_memories"].append(memory)
                    analysis["cleanup_candidates"].append({
                        "id": memory["id"],
                        "reason": "已完成",
                        "content_preview": content[:100] + "..." if len(content) > 100 else content
                    })
                else:
                    analysis["active_memories"].append(memory)
                
                # 檢查是否為舊記憶
                try:
                    created_at = memory.get("created_at") or memory.get("timestamp")
                    if created_at:
                        if isinstance(created_at, str):
                            memory_time = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        else:
                            memory_time = created_at
                        
                        if current_time - memory_time > timedelta(days=30):
                            analysis["old_memories"].append(memory)
                            if memory not in analysis["cleanup_candidates"]:
                                analysis["cleanup_candidates"].append({
                                    "id": memory["id"],
                                    "reason": "超過30天",
                                    "content_preview": content[:100] + "..." if len(content) > 100 else content
                                })
                except Exception as e:
                    print(f"⚠️ 解析時間失敗: {e}")
            
            return analysis
            
        except Exception as e:
            return {"error": f"分析記憶失敗: {str(e)}"}
    
    def _is_completed_memory(self, content: str) -> bool:
        """判斷是否為已完成的記憶"""
        completed_keywords = [
            "已完成", "完成", "成功", "✅", "已處理", "處理完成",
            "已解決", "解決", "finished", "completed", "done",
            "success", "已建立", "已創建", "已生成"
        ]
        
        # 檢查是否包含完成關鍵字
        for keyword in completed_keywords:
            if keyword in content:
                return True
        
        # 檢查是否為任務完成記錄
        task_patterns = [
            r"任務.*完成",
            r"工作.*完成",
            r"處理.*成功",
            r"建立.*成功",
            r"創建.*成功"
        ]
        
        for pattern in task_patterns:
            if re.search(pattern, content):
                return True
        
        return False
    
    def cleanup_memories(self, cleanup_strategy: str = "completed", 
                        days_threshold: int = 30, 
                        user_id: str = "mcp_system",
                        dry_run: bool = True) -> Dict[str, Any]:
        """清理記憶"""
        if not self.memory_system:
            return {"error": "記憶系統不可用"}
        
        try:
            analysis = self.analyze_memories(user_id)
            if "error" in analysis:
                return analysis
            
            cleanup_list = []
            
            if cleanup_strategy == "completed":
                cleanup_list = [mem for mem in analysis["cleanup_candidates"] 
                              if mem["reason"] == "已完成"]
            elif cleanup_strategy == "old":
                cleanup_list = [mem for mem in analysis["cleanup_candidates"] 
                              if f"超過{days_threshold}天" in mem["reason"]]
            elif cleanup_strategy == "all_candidates":
                cleanup_list = analysis["cleanup_candidates"]
            
            if dry_run:
                return {
                    "dry_run": True,
                    "strategy": cleanup_strategy,
                    "total_candidates": len(cleanup_list),
                    "cleanup_list": cleanup_list,
                    "message": "這是預覽模式，沒有實際刪除記憶"
                }
            
            # 實際執行清理
            cleanup_results = []
            backup_data = []
            
            for candidate in cleanup_list:
                memory_id = candidate["id"]
                
                # 備份記憶
                memory_data = next((mem for mem in analysis["completed_memories"] + analysis["active_memories"] 
                                  if mem["id"] == memory_id), None)
                if memory_data:
                    backup_data.append(memory_data)
                
                # 刪除記憶
                delete_result = self.memory_system.delete_memory(memory_id)
                cleanup_results.append({
                    "memory_id": memory_id,
                    "success": delete_result.get("success", False),
                    "error": delete_result.get("error"),
                    "preview": candidate["content_preview"]
                })
            
            # 保存備份
            if backup_data:
                backup_path = f"memory_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                try:
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        json.dump({
                            "backup_info": {
                                "timestamp": datetime.now().isoformat(),
                                "strategy": cleanup_strategy,
                                "total_memories": len(backup_data)
                            },
                            "memories": backup_data
                        }, f, ensure_ascii=False, indent=2)
                    print(f"💾 記憶備份已保存: {backup_path}")
                except Exception as e:
                    print(f"⚠️ 備份保存失敗: {e}")
            
            successful_cleanups = sum(1 for result in cleanup_results if result["success"])
            
            return {
                "dry_run": False,
                "strategy": cleanup_strategy,
                "total_processed": len(cleanup_results),
                "successful_cleanups": successful_cleanups,
                "failed_cleanups": len(cleanup_results) - successful_cleanups,
                "backup_created": len(backup_data) > 0,
                "cleanup_results": cleanup_results
            }
            
        except Exception as e:
            return {"error": f"清理記憶失敗: {str(e)}"}
    
    def restore_memories(self, backup_file: str) -> Dict[str, Any]:
        """從備份恢復記憶"""
        if not self.memory_system:
            return {"error": "記憶系統不可用"}
        
        try:
            if not os.path.exists(backup_file):
                return {"error": f"備份檔案不存在: {backup_file}"}
            
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            memories = backup_data.get("memories", [])
            restore_results = []
            
            for memory in memories:
                # 恢復記憶
                result = self.memory_system.add_memory(
                    content=memory["content"],
                    user_id=memory.get("user_id", "mcp_system"),
                    metadata=memory.get("metadata", {})
                )
                
                restore_results.append({
                    "original_id": memory["id"],
                    "new_id": result.get("memory_id"),
                    "success": result.get("success", False),
                    "error": result.get("error")
                })
            
            successful_restores = sum(1 for result in restore_results if result["success"])
            
            return {
                "backup_file": backup_file,
                "total_memories": len(memories),
                "successful_restores": successful_restores,
                "failed_restores": len(restore_results) - successful_restores,
                "restore_results": restore_results
            }
            
        except Exception as e:
            return {"error": f"恢復記憶失敗: {str(e)}"}
    
    def get_cleanup_report(self, user_id: str = "mcp_system") -> Dict[str, Any]:
        """生成清理報告"""
        if not self.memory_system:
            return {"error": "記憶系統不可用"}
        
        try:
            analysis = self.analyze_memories(user_id)
            if "error" in analysis:
                return analysis
            
            stats = self.memory_system.get_memory_statistics()
            
            report = {
                "report_timestamp": datetime.now().isoformat(),
                "user_id": user_id,
                "memory_overview": {
                    "total_memories": analysis["total_memories"],
                    "completed_memories": len(analysis["completed_memories"]),
                    "active_memories": len(analysis["active_memories"]),
                    "old_memories": len(analysis["old_memories"]),
                    "cleanup_candidates": len(analysis["cleanup_candidates"])
                },
                "memory_types": analysis["memory_types"],
                "cleanup_recommendations": [],
                "system_info": stats.get("system_info", {})
            }
            
            # 生成清理建議
            if len(analysis["completed_memories"]) > 10:
                report["cleanup_recommendations"].append({
                    "type": "completed_cleanup",
                    "priority": "high",
                    "description": f"建議清理 {len(analysis['completed_memories'])} 個已完成的記憶",
                    "command": "cleanup_memories(cleanup_strategy='completed', dry_run=False)"
                })
            
            if len(analysis["old_memories"]) > 20:
                report["cleanup_recommendations"].append({
                    "type": "old_cleanup",
                    "priority": "medium",
                    "description": f"建議清理 {len(analysis['old_memories'])} 個超過30天的記憶",
                    "command": "cleanup_memories(cleanup_strategy='old', dry_run=False)"
                })
            
            if analysis["total_memories"] > 100:
                report["cleanup_recommendations"].append({
                    "type": "general_cleanup",
                    "priority": "low",
                    "description": "記憶總數較多，建議定期清理以保持系統效率",
                    "command": "cleanup_memories(cleanup_strategy='all_candidates', dry_run=True)"
                })
            
            return report
            
        except Exception as e:
            return {"error": f"生成清理報告失敗: {str(e)}"}


def main():
    """主函數"""
    print("🧹 記憶清理工具")
    print("=" * 50)
    
    cleanup_tool = MemoryCleanupTool()
    
    if not cleanup_tool.memory_system:
        print("❌ 記憶系統不可用，無法執行清理")
        return
    
    # 生成清理報告
    print("\n📊 生成清理報告...")
    report = cleanup_tool.get_cleanup_report()
    
    if "error" in report:
        print(f"❌ 報告生成失敗: {report['error']}")
        return
    
    print(f"📋 記憶概覽:")
    overview = report["memory_overview"]
    print(f"   總記憶數: {overview['total_memories']}")
    print(f"   已完成記憶: {overview['completed_memories']}")
    print(f"   活躍記憶: {overview['active_memories']}")
    print(f"   舊記憶: {overview['old_memories']}")
    print(f"   清理候選: {overview['cleanup_candidates']}")
    
    print(f"\n📊 記憶類型分布:")
    for mem_type, count in report["memory_types"].items():
        print(f"   {mem_type}: {count}")
    
    print(f"\n💡 清理建議:")
    for i, recommendation in enumerate(report["cleanup_recommendations"], 1):
        print(f"   {i}. [{recommendation['priority'].upper()}] {recommendation['description']}")
        print(f"      命令: {recommendation['command']}")
    
    # 預覽清理
    print(f"\n🔍 預覽已完成記憶清理...")
    preview = cleanup_tool.cleanup_memories(cleanup_strategy="completed", dry_run=True)
    
    if "error" in preview:
        print(f"❌ 預覽失敗: {preview['error']}")
        return
    
    print(f"📋 清理預覽結果:")
    print(f"   策略: {preview['strategy']}")
    print(f"   候選數量: {preview['total_candidates']}")
    
    if preview['total_candidates'] > 0:
        print(f"\n📝 清理候選列表:")
        for i, candidate in enumerate(preview['cleanup_list'][:5], 1):
            print(f"   {i}. {candidate['reason']}: {candidate['content_preview']}")
        
        if len(preview['cleanup_list']) > 5:
            print(f"   ... 還有 {len(preview['cleanup_list']) - 5} 個候選項目")
        
        # 詢問是否執行清理
        print(f"\n❓ 是否要執行清理？(y/N): ", end="")
        try:
            user_input = input().strip().lower()
            if user_input in ['y', 'yes']:
                print(f"\n🧹 執行記憶清理...")
                result = cleanup_tool.cleanup_memories(cleanup_strategy="completed", dry_run=False)
                
                if "error" in result:
                    print(f"❌ 清理失敗: {result['error']}")
                else:
                    print(f"✅ 清理完成:")
                    print(f"   處理總數: {result['total_processed']}")
                    print(f"   成功清理: {result['successful_cleanups']}")
                    print(f"   失敗清理: {result['failed_cleanups']}")
                    print(f"   備份創建: {'是' if result['backup_created'] else '否'}")
            else:
                print("🚫 取消清理操作")
        except KeyboardInterrupt:
            print("\n🚫 操作被中斷")
    else:
        print("✅ 沒有需要清理的已完成記憶")


if __name__ == '__main__':
    main()