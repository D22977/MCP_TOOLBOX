import json

with open('MCP_Toolbox/data/project_tools_registry.json', 'r', encoding='utf-8') as f:
    registry = json.load(f)

print(f"📊 專案工具箱狀態:")
print(f"  總工具數: {registry['total_tools']}")
print(f"  最後更新: {registry['last_updated']}")

# 檢查完整驗證系統
validation_tool = None
for tool in registry['tools']:
    if tool['id'] == 'complete_validation_system':
        validation_tool = tool
        break

if validation_tool:
    print(f"\n✅ 完整驗證系統已註冊:")
    print(f"  名稱: {validation_tool['name']}")
    print(f"  執行命令: {validation_tool['detailed_usage']['command']}")
    print(f"  預估時間: {validation_tool['detailed_usage']['execution_time']}")
    print(f"  驗證層級: {len(validation_tool['validation_layers'])} 層")
    
    print(f"\n📋 驗證流程:")
    for i, step in enumerate(validation_tool['detailed_usage']['validation_process'], 1):
        print(f"  {i}. {step}")
    
    print(f"\n🎯 成功標準:")
    criteria = validation_tool['detailed_usage']['success_criteria']
    for key, value in criteria.items():
        print(f"  {key}: {value}")
else:
    print("❌ 完整驗證系統未找到")