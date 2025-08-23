#!/usr/bin/env python3
"""
更新軟體架構與開發文件整合腳本
將所有文件更新以反映新的 CLI 整合。
"""

import sys
import os
from pathlib import Path

# 添加當前目錄和 MCP_Toolbox 到 Python 路徑
project_root = Path(__file__).resolve().parent
mcp_toolbox_path = project_root / "MCP_Toolbox"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(mcp_toolbox_path))

def update_readme():
    """更新 README.md"""
    readme_path = project_root / "README.md"
    if readme_path.exists():
        with open(readme_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加 CLI 相關信息
        cli_section = """
## 命令行界面 (CLI)

本專案包含一個整合的命令行界面 `mcp-cli.py`，允許用戶通過命令行與 MCP 生態系統進行交互。

### 功能

- 查詢專案狀態 (`mcp-cli.py status`)
- 管理任務 (`mcp-cli.py tasks`, `mcp-cli.py create-task`, ...)
- (未來) 調用工具
- (未來) 與 Qwen CLI / Gemini CLI 整合

### 使用方式

```bash
# 查看幫助
python mcp-cli.py --help

# 查看專案狀態
python mcp-cli.py status

# 創建新任務
python mcp-cli.py create-task "實現用戶登入功能"

# 列出所有任務
python mcp-cli.py tasks
```

有關更多 CLI 命令，請參閱 `mcp-cli.py` 的幫助輸出。
"""
        
        if "## 命令行界面 (CLI)" not in content:
            # 在 '## 說明' 之後添加 CLI 部分
            if "## 說明" in content:
                parts = content.split("## 說明", 1)
                updated_content = parts[0] + "## 命令行界面 (CLI)\n" + cli_section + "\n## 說明" + parts[1]
            else:
                # 如果沒有 '## 說明'，則添加到文件末尾
                updated_content = content + "\n" + cli_section
        
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print("[UPDATE] README.md 已更新")

def update_project_summary():
    """更新 PROJECT_SUMMARY.md"""
    summary_path = mcp_toolbox_path / "docs" / "PROJECT_SUMMARY.md"
    if summary_path.exists():
        with open(summary_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加 CLI 相關信息到第 4 節 "與 Qwen CLI / Gemini CLI 的協作"
        if "## 4. 與 Qwen CLI / Gemini CLI 的協作" in content:
            cli_update = """
### 4. 與 Qwen CLI / Gemini CLI 的協作

*   **作為 MCP 服務發現者**: Qwen CLI / Gemini CLI 可以配置為連接到未來開發的 MCP Toolbox `Tool Search API`，以此發現包括 `bmad-api-service` 在內的所有可用工具。
*   **作為任務協調者**: 用戶可以告訴 Qwen CLI / Gemini CLI "用 BMAD 的 PM Agent 生成一份 PRD"。CLI 可以通過 MCP Tool Discovery 找到 BMAD 服務的地址和端點，然後直接向 `http://localhost:3000/agents/dispatch` 發送 HTTP 請求。
*   **作為智能前端**: Qwen CLI / Gemini CLI 負責高級的自然語言理解和用戶交互，而 BMAD + MCP Toolbox 則負責結構化、可程式化的 Agent 執行和強大的工具調用。
*   **作為本地 CLI 工具**: 本地的 `mcp-cli.py` 提供了直接與 MCP Toolbox 和 BMAD API Service 交互的命令行界面，方便開發和調試。它可以查詢狀態、管理任務，是整合生態系統的重要組成部分。
"""
            updated_content = content.replace(
                "## 4. 與 Qwen CLI / Gemini CLI 的協作" + content.split("## 4. 與 Qwen CLI / Gemini CLI 的協作")[1].split("##")[0],
                "## 4. 與 Qwen CLI / Gemini CLI 的協作\n" + cli_update
            )
            
            with open(summary_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print("[UPDATE] PROJECT_SUMMARY.md 已更新")

def update_next_steps():
    """更新 next_steps.md"""
    next_steps_path = mcp_toolbox_path / "docs" / "next_steps.md"
    if next_steps_path.exists():
        with open(next_steps_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 添加 CLI 相關的下一步
        cli_step = """
### 7. 完善 MCP CLI 功能

*   **操作**: 
    *   擴充 `mcp-cli.py` 的功能，增加調用已註冊工具的命令 (例如 `mcp-cli.py call-tool <tool_id> --params ...`)。
    *   在 `mcp-cli.py` 中增加與 Qwen CLI / Gemini CLI 交互的命令或腳本，實現從本地 CLI 到 AI CLI 的橋接。
    *   為 `mcp-cli.py` 添加更豐富的輸出格式 (如 JSON, YAML)。
*   **預期**: 擁有一個功能完整的本地命令行工具，可以作為與 MCP 生態系統交互的主要入口之一。
"""
        
        if "### 7. 完善 MCP CLI 功能" not in content:
            # 在文件末尾添加新的步驟
            updated_content = content.rstrip() + "\n" + cli_step
            with open(next_steps_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print("[UPDATE] next_steps.md 已更新")

def update_architecture_docs():
    """更新架構相關文件"""
    # 更新 MCP_Toolbox_軟體架構.md
    arch_path = mcp_toolbox_path / "docs" / "MCP_Toolbox_軟體架構.md"
    if arch_path.exists():
        with open(arch_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        cli_ref = """
*   **命令行界面 (`mcp-cli.py`)**: 提供本地命令行訪問入口，方便開發、調試和直接操作工具箱及記憶系統。
"""
        
        if "*   **命令行界面" not in content:
            # 在 '## 2. 系統架構' 部分的結構描述後添加 CLI 引用
            if "## 2. 系統架構" in content:
                parts = content.split("## 2. 系統架構", 1)
                if "*   **`core/` - 核心模組**" in parts[1]:
                    core_parts = parts[1].split("*   **`core/` - 核心模組**", 1)
                    updated_part1 = core_parts[0] + "*   **命令行界面 (`mcp-cli.py`)**: 提供本地命令行訪問入口，方便開發、調試和直接操作工具箱及記憶系統。\n*   **`core/` - 核心模組**" + core_parts[1]
                    updated_content = parts[0] + "## 2. 系統架構" + updated_part1
                else:
                    updated_content = parts[0] + "## 2. 系統架構" + parts[1].replace(
                        "```",
                        "*   **命令行界面 (`mcp-cli.py`)**: 提供本地命令行訪問入口，方便開發、調試和直接操作工具箱及記憶系統。\n```",
                        1
                    )
                
                with open(arch_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)
                print("[UPDATE] MCP_Toolbox_軟體架構.md 已更新")

def main():
    """主函數"""
    print("[UPDATE] 開始更新軟體架構與開發文件以整合 CLI...")
    
    update_readme()
    update_project_summary()
    update_next_steps()
    update_architecture_docs()
    
    print("[UPDATE] 文件更新完成。")

if __name__ == "__main__":
    main()