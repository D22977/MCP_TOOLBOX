#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
統一記憶載入系統
整合記憶憲法和工具管理的統一啟動介面
"""

import sys
import os
from pathlib import Path

# 添加路徑
sys.path.append('.')
sys.path.append('MCP_Toolbox')

try:
    from MCP_Toolbox.core.unified_memory_startup import unified_memory_startup
    
    print("🚀 正在啟動統一記憶系統...")
    
    # 使用統一記憶啟動系統
    startup_system = unified_memory_startup()
    
    if startup_system:
        print("\n🎯 記憶系統啟動成功！")
        
        # 搜尋重要記憶
        print("\n🔍 搜尋重要記憶...")
        
        memory = startup_system.memory_system
        user_preferences = memory.search_memories("用戶偏好", limit=3)
        ai_commitments = memory.search_memories("承諾", limit=5)
        important_questions = memory.search_memories("關鍵問題", limit=3)
        
        print(f"   用戶偏好: {len(user_preferences)} 個")
        for pref in user_preferences:
            print(f"     - {pref['content'][:60]}...")
        
        print(f"   AI 承諾: {len(ai_commitments)} 個")
        for commit in ai_commitments:
            print(f"     - {commit['content'][:60]}...")
        
        print(f"   重要問題: {len(important_questions)} 個")
        for question in important_questions:
            print(f"     - {question['content'][:60]}...")
        
        # 讀取記憶簡報
        briefing_path = Path("MCP_Toolbox/data/ai_memory_briefing.md")
        if briefing_path.exists():
            print(f"\n📋 記憶簡報已找到: {briefing_path}")
            with open(briefing_path, 'r', encoding='utf-8') as f:
                briefing = f.read()
            print("✅ 記憶簡報載入成功")
            print(f"簡報長度: {len(briefing)} 字符")
        else:
            print("⚠️ 記憶簡報檔案不存在")
        
        # 顯示記憶憲法狀態
        if startup_system.constitution_loaded:
            print(f"\n📜 記憶憲法已載入:")
            for rule in startup_system.constitution.get('rules', []):
                print(f"   {rule['id']}. {rule['title']}")
        
        print("\n✅ 統一記憶系統載入完成！")
        print("💡 系統已遵循記憶憲法規則，可以開始工作")
        
    else:
        print("❌ 統一記憶系統啟動失敗")
    
except Exception as e:
    print(f"❌ 記憶載入失敗: {str(e)}")
    import traceback
    traceback.print_exc()