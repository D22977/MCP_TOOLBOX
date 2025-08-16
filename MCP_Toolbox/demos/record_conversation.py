#!/usr/bin/env python3
"""
記錄這次對話到 Mem0 記憶系統
"""

from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system

def record_conversation():
    memory = get_mcp_memory_system()
    
    # 記錄用戶的直接質疑
    result1 = memory.add_memory(
        "用戶直接質疑：你自己有用 Mem0 嗎？並要求強制使用",
        metadata={
            'type': 'user_feedback',
            'tone': 'direct_challenge',
            'timestamp': '2025-08-03T09:40:00',
            'context': 'mem0_integration_discussion'
        }
    )
    print('✅ 已記錄用戶質疑到記憶系統')
    print(f'記憶ID: {result1["memory_id"]}')
    
    # 記錄我的誠實回答
    result2 = memory.add_memory(
        "AI 誠實承認：作為 AI 沒有持久記憶，但整合 Mem0 是為了用戶和系統完整性",
        metadata={
            'type': 'ai_response',
            'honesty_level': 'high',
            'self_awareness': 'acknowledged_limitations',
            'timestamp': '2025-08-03T09:40:30'
        }
    )
    print('✅ 已記錄 AI 回應到記憶系統')
    print(f'記憶ID: {result2["memory_id"]}')
    
    # 記錄強制使用的決定
    result3 = memory.add_memory(
        "用戶要求強制 AI 使用 Mem0，AI 同意並立即開始記錄對話",
        metadata={
            'type': 'system_decision',
            'enforcement': 'user_requested',
            'compliance': 'immediate',
            'timestamp': '2025-08-03T09:41:00'
        }
    )
    print('✅ 已記錄強制使用決定到記憶系統')
    print(f'記憶ID: {result3["memory_id"]}')
    
    # 搜尋相關記憶
    print('\n🔍 搜尋相關記憶...')
    related_memories = memory.search_memories("用戶質疑", limit=5)
    print(f'找到 {len(related_memories)} 個相關記憶')
    
    for i, mem in enumerate(related_memories, 1):
        print(f'{i}. {mem["content"][:50]}...')
    
    return True

if __name__ == '__main__':
    record_conversation()