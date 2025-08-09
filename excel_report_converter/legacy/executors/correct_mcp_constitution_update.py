#!/usr/bin/env python3
"""
正確的MCP憲法更新器
更新MCP_Toolbox的記憶憲法，而不是excel_report_converter的AI交接憲法
"""

import json
import os
from datetime import datetime

def update_mcp_constitution():
    """更新MCP_Toolbox的記憶憲法"""
    
    print("🏛️ 正確更新MCP_Toolbox記憶憲法")
    print("=" * 50)
    
    constitution_path = "MCP_Toolbox/config/memory_constitution.json"
    
    if not os.path.exists(constitution_path):
        print(f"❌ MCP憲法檔案不存在: {constitution_path}")
        return False
    
    try:
        # 讀取現有憲法
        with open(constitution_path, 'r', encoding='utf-8') as f:
            constitution = json.load(f)
        
        print(f"📋 當前憲法版本: {constitution.get('version', 'Unknown')}")
        print(f"📋 現有規則數量: {len(constitution.get('rules', []))}")
        
        # 檢查是否已有AI接手檢查規則
        existing_rule_ids = [rule['id'] for rule in constitution.get('rules', [])]
        
        if '2.5' not in existing_rule_ids:
            # 添加新的AI接手檢查規則
            new_rule = {
                "id": "2.5",
                "title": "AI接手MCP工具檢查",
                "description": "新AI接手專案後必須檢查MCP工具可用性和整合狀態",
                "enforcement": "mandatory",
                "violations": "mcp_integration_failure",
                "checklist": [
                    "檢查Context7服務可用性",
                    "驗證MCP工具註冊表載入",
                    "測試代碼分析和文檔生成功能",
                    "確認專案工具註冊表更新",
                    "記錄MCP使用計劃和效果"
                ]
            }
            
            constitution['rules'].append(new_rule)
            
            # 更新版本和時間
            constitution['version'] = "1.1.0"
            constitution['last_updated'] = datetime.now().isoformat()
            constitution['update_reason'] = "添加AI接手MCP工具檢查規則"
            
            # 更新執行機制
            if 'enforcement_mechanisms' not in constitution:
                constitution['enforcement_mechanisms'] = {}
            
            constitution['enforcement_mechanisms']['ai_handover_mcp_check'] = True
            
            # 儲存更新後的憲法
            with open(constitution_path, 'w', encoding='utf-8') as f:
                json.dump(constitution, f, ensure_ascii=False, indent=2)
            
            print("✅ MCP憲法已更新")
            print("📋 新增規則 2.5: AI接手MCP工具檢查")
            print(f"📋 版本更新: 1.0.0 → 1.1.0")
            
            return True
        else:
            print("ℹ️ MCP憲法已包含AI接手檢查規則")
            return True
            
    except Exception as e:
        print(f"❌ 更新MCP憲法失敗: {e}")
        return False

def update_project_tools_registry():
    """更新專案工具註冊表"""
    
    print("\n🔧 更新專案工具註冊表")
    print("-" * 30)
    
    registry_path = "MCP_Toolbox/data/project_tools_registry.json"
    
    if not os.path.exists(registry_path):
        print(f"❌ 專案工具註冊表不存在: {registry_path}")
        return False
    
    try:
        with open(registry_path, 'r', encoding='utf-8') as f:
            registry = json.load(f)
        
        # 添加MCP檢查工具
        mcp_check_tool = {
            "name": "MCP強制檢查機制",
            "type": "validation",
            "description": "確保AI接手時檢查MCP工具可用性",
            "files": [
                "MCP_USAGE_CHECKLIST.md",
                "mcp_reminder.py"
            ],
            "created_date": datetime.now().isoformat(),
            "status": "active",
            "usage_count": 0,
            "last_used": None
        }
        
        # 檢查是否已存在
        existing_tools = [tool['name'] for tool in registry.get('tools', [])]
        
        if mcp_check_tool['name'] not in existing_tools:
            if 'tools' not in registry:
                registry['tools'] = []
            
            registry['tools'].append(mcp_check_tool)
            registry['last_updated'] = datetime.now().isoformat()
            registry['total_tools'] = len(registry['tools'])
            
            with open(registry_path, 'w', encoding='utf-8') as f:
                json.dump(registry, f, ensure_ascii=False, indent=2)
            
            print("✅ 專案工具註冊表已更新")
            print(f"📋 新增工具: {mcp_check_tool['name']}")
            
            return True
        else:
            print("ℹ️ MCP檢查工具已在註冊表中")
            return True
            
    except Exception as e:
        print(f"❌ 更新專案工具註冊表失敗: {e}")
        return False

def create_mcp_usage_guide():
    """為excel_report_converter專案創建MCP使用指南"""
    
    print("\n📖 創建專案MCP使用指南")
    print("-" * 30)
    
    guide_path = "MCP_USAGE_GUIDE.md"
    
    guide_content = """# Excel Report Converter - MCP使用指南

## 🎯 **專案概述**
本專案使用MCP_Toolbox作為輔助工具，提升開發效率和代碼品質。

## 🔧 **MCP工具整合狀態**
- ✅ Context7服務：代碼分析和文檔生成
- ✅ 統一記憶系統：專案記憶管理
- ✅ 專案工具註冊表：工具管理和追蹤

## 📋 **使用檢查清單**

### 🚀 **AI接手時必須檢查**
- [ ] 執行 `python mcp_reminder.py` 檢查MCP狀態
- [ ] 驗證Context7服務可用性
- [ ] 檢查專案工具註冊表更新
- [ ] 測試MCP工具基本功能

### 💻 **開發過程中使用**
- [ ] 使用Context7進行代碼分析
- [ ] 利用MCP工具生成文檔
- [ ] 記錄工具使用效果
- [ ] 更新專案工具註冊表

### 📝 **交接準備時**
- [ ] 記錄MCP工具使用情況
- [ ] 更新MCP使用最佳實踐
- [ ] 為下一個AI準備MCP指南

## 🏛️ **遵循規範**
本專案遵循MCP_Toolbox記憶憲法，特別是：
- 規則2.1：強制使用MCP工具箱
- 規則2.2：工具記憶登記制
- 規則2.5：AI接手MCP工具檢查

## 🔗 **相關檔案**
- `MCP_Toolbox/config/memory_constitution.json` - MCP憲法
- `MCP_Toolbox/data/project_tools_registry.json` - 工具註冊表
- `AI_HANDOVER_CONSTITUTION.md` - 專案交接憲法（獨立於MCP憲法）
"""
    
    try:
        with open(guide_path, 'w', encoding='utf-8') as f:
            f.write(guide_content)
        
        print(f"✅ MCP使用指南已創建: {guide_path}")
        return True
        
    except Exception as e:
        print(f"❌ 創建MCP使用指南失敗: {e}")
        return False

def main():
    """主函數"""
    
    print("🔧 正確的MCP憲法更新程序")
    print("=" * 60)
    print("📁 MCP_Toolbox (通用工具箱) ← 更新憲法")
    print("📁 excel_report_converter (具體專案) ← 保持專案法規")
    print()
    
    success_count = 0
    
    # 1. 更新MCP憲法
    if update_mcp_constitution():
        success_count += 1
    
    # 2. 更新專案工具註冊表
    if update_project_tools_registry():
        success_count += 1
    
    # 3. 創建專案MCP使用指南
    if create_mcp_usage_guide():
        success_count += 1
    
    print("\n" + "=" * 60)
    print(f"🎉 完成 {success_count}/3 項更新")
    
    if success_count == 3:
        print("✅ 所有MCP相關更新已正確完成")
        print("\n📋 更新摘要:")
        print("  🏛️ MCP_Toolbox憲法: 新增規則2.5")
        print("  🔧 專案工具註冊表: 新增MCP檢查工具")
        print("  📖 專案MCP指南: 創建使用指南")
        print("\n💡 excel_report_converter的AI_HANDOVER_CONSTITUTION.md保持獨立")
    else:
        print("⚠️ 部分更新失敗，請檢查錯誤訊息")
    
    return success_count == 3

if __name__ == '__main__':
    main()