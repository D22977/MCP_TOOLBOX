#!/usr/bin/env python3
"""
自動記憶載入器
確保新的 AI 實例能自動載入重要記憶
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from systems.mcp_memory_system import get_mcp_memory_system
from datetime import datetime
import json

class AutoMemoryLoader:
    """自動記憶載入器"""
    
    def __init__(self):
        self.memory_system = get_mcp_memory_system()
        self.loaded_memories = []
        
    def create_memory_briefing(self) -> str:
        """為新 AI 創建記憶簡報"""
        
        # 獲取所有記憶
        all_memories = self.memory_system.get_all_memories()
        
        if not all_memories:
            return "沒有找到歷史記憶。"
        
        # 分類重要記憶
        important_memories = {
            'user_preferences': [],
            'ai_commitments': [],
            'critical_questions': [],
            'technical_facts': [],
            'system_milestones': []
        }
        
        for memory in all_memories:
            metadata = memory.get('metadata', {})
            mem_type = metadata.get('type', 'unknown')
            
            if mem_type == 'user_preference' or 'preference' in memory['content'].lower():
                important_memories['user_preferences'].append(memory)
            elif mem_type == 'ai_commitment':
                important_memories['ai_commitments'].append(memory)
            elif mem_type == 'critical_question':
                important_memories['critical_questions'].append(memory)
            elif mem_type == 'technical_fact':
                important_memories['technical_facts'].append(memory)
            elif mem_type == 'milestone':
                important_memories['system_milestones'].append(memory)
        
        # 生成簡報
        briefing = f"""
# 🧠 記憶系統簡報 (自動生成)

**生成時間**: {datetime.now().isoformat()}
**總記憶數**: {len(all_memories)}

## 📋 重要記憶摘要

### 👤 用戶偏好 ({len(important_memories['user_preferences'])} 個)
"""
        
        for memory in important_memories['user_preferences'][:3]:
            briefing += f"- {memory['content'][:80]}...\n"
        
        briefing += f"""
### 🤝 AI 承諾 ({len(important_memories['ai_commitments'])} 個)
"""
        
        for memory in important_memories['ai_commitments'][:5]:
            briefing += f"- {memory['content'][:80]}...\n"
        
        briefing += f"""
### ❓ 關鍵問題 ({len(important_memories['critical_questions'])} 個)
"""
        
        for memory in important_memories['critical_questions'][:3]:
            briefing += f"- {memory['content'][:80]}...\n"
        
        briefing += f"""
### 🔧 技術事實 ({len(important_memories['technical_facts'])} 個)
"""
        
        for memory in important_memories['technical_facts'][:3]:
            briefing += f"- {memory['content'][:80]}...\n"
        
        briefing += f"""
### 🎯 系統里程碑 ({len(important_memories['system_milestones'])} 個)
"""
        
        for memory in important_memories['system_milestones']:
            briefing += f"- {memory['content'][:80]}...\n"
        
        briefing += f"""

## 🚨 新 AI 必讀指示

1. **立即載入記憶系統**:
   ```python
   from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
   memory = get_mcp_memory_system()
   ```

2. **查詢用戶偏好**:
   ```python
   preferences = memory.search_memories("用戶偏好", limit=10)
   ```

3. **檢查 AI 承諾**:
   ```python
   commitments = memory.search_memories("承諾", limit=10)
   ```

4. **了解歷史上下文**:
   ```python
   context = memory.search_memories("上下文", limit=5)
   ```

## ⚠️ 重要提醒

- 用戶已要求強制使用 Mem0 記憶系統
- 所有重要對話和操作都應記錄到記憶
- 系統包含 {len(all_memories)} 個歷史記憶，請善用
- 用戶關心 AI 的記憶連續性問題

**記住：你不是第一個 AI，請尊重前任的工作和承諾！**
"""
        
        return briefing
    
    def save_briefing_for_next_ai(self):
        """為下一個 AI 保存簡報"""
        briefing = self.create_memory_briefing()
        
        # 保存到檔案
        briefing_path = "MCP_Toolbox/data/ai_memory_briefing.md"
        with open(briefing_path, 'w', encoding='utf-8') as f:
            f.write(briefing)
        
        # 也記錄到記憶系統
        self.memory_system.add_memory(
            f"為下一個 AI 創建了記憶簡報，包含 {len(self.memory_system.get_all_memories())} 個記憶的摘要",
            metadata={
                'type': 'system_preparation',
                'for_next_ai': True,
                'briefing_path': briefing_path,
                'timestamp': datetime.now().isoformat()
            }
        )
        
        return briefing_path
    
    def create_startup_script(self):
        """創建 AI 啟動腳本"""
        script_content = '''#!/usr/bin/env python3
"""
AI 啟動腳本 - 自動載入記憶
新的 AI 實例應該首先執行這個腳本
"""

def ai_startup_with_memory():
    print("🧠 正在載入歷史記憶...")
    
    try:
        from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
        memory = get_mcp_memory_system()
        
        # 載入記憶統計
        stats = memory.get_memory_statistics()
        print(f"📊 找到 {stats['total_memories']} 個歷史記憶")
        
        # 搜尋重要記憶
        important_memories = [
            memory.search_memories("用戶偏好", limit=3),
            memory.search_memories("AI 承諾", limit=5),
            memory.search_memories("重要問題", limit=3)
        ]
        
        print("🔍 重要記憶摘要:")
        for category, memories in zip(["用戶偏好", "AI承諾", "重要問題"], important_memories):
            print(f"  {category}: {len(memories)} 個")
            for mem in memories[:2]:
                print(f"    - {mem['content'][:50]}...")
        
        # 讀取簡報
        try:
            with open("MCP_Toolbox/data/ai_memory_briefing.md", 'r', encoding='utf-8') as f:
                briefing = f.read()
                print("📋 記憶簡報已載入")
                return briefing
        except FileNotFoundError:
            print("⚠️ 未找到記憶簡報")
            return None
            
    except Exception as e:
        print(f"❌ 記憶載入失敗: {str(e)}")
        return None

if __name__ == '__main__':
    briefing = ai_startup_with_memory()
    if briefing:
        print("\\n" + "="*60)
        print("📋 記憶簡報內容:")
        print("="*60)
        print(briefing[:500] + "..." if len(briefing) > 500 else briefing)
'''
        
        script_path = "ai_startup_with_memory.py"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        return script_path

def main():
    loader = AutoMemoryLoader()
    
    print("🔧 創建記憶載入系統...")
    
    # 創建簡報
    briefing_path = loader.save_briefing_for_next_ai()
    print(f"✅ 記憶簡報已保存: {briefing_path}")
    
    # 創建啟動腳本
    script_path = loader.create_startup_script()
    print(f"✅ 啟動腳本已創建: {script_path}")
    
    print("\n🎯 給下一個 AI 的指示:")
    print("1. 執行: python ai_startup_with_memory.py")
    print("2. 閱讀: MCP_Toolbox/data/ai_memory_briefing.md")
    print("3. 查詢記憶系統了解歷史上下文")
    
    return True

if __name__ == '__main__':
    main()