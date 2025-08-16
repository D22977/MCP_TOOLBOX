#!/usr/bin/env python3
from MCP_Toolbox.systems.mcp_memory_system import get_mcp_memory_system
from datetime import datetime

def main():
    memory = get_mcp_memory_system()
    content = (
        "開發實務備註: acli rovodev CLI 在執行 .py 檔案時會當機。"
        " 已於 MCP Toolbox 設定可用的 Python 執行路徑與測試工具；"
        " 建議以 MCP Toolbox 的 Python 執行機制替代直接用 acli 執行。"
        " (已驗證可行)"
    )
    metadata = {
        "type": "best_practice",
        "category": "cli_workaround",
        "issue": "acli_cli_crash_on_python",
        "workaround": "use_mcp_toolbox_python_execution",
        "status": "verified",
        "verified_at": datetime.now().isoformat(),
        "source": "user_report",
        "reliability": "verified",
        "tags": ["acli", "rovodev", "cli", "python", ".py", "mcp_toolbox", "workaround"],
        "recommended_action": "執行 .py 時改用 MCP Toolbox 的 Python 執行/測試工具，而非 acli",
        "timestamp": datetime.now().isoformat()
    }
    result = memory.add_memory(content, user_id="mcp_system", metadata=metadata)
    print(result)

if __name__ == "__main__":
    main()
