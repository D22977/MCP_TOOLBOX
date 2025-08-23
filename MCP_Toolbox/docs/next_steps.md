# Next Steps for Qwen CLI and BMAD-MCP Integration

This document summarizes the immediate next steps to verify the fix for the Qwen CLI `taskkill` issue and continue with the BMAD-MCP integration.

## 1. Verify Qwen CLI Fix

### Action
Start Qwen CLI in debug mode to see if the `taskkill` problem is resolved.

### Command
```bash
qwen --debug
```

### Expected Outcome
- Qwen CLI should start without automatically executing `taskkill /IM node.exe /F`.
- Debug logs should provide more information about the startup process.
- You should be able to interact with the CLI normally.

### If the Problem Persists
1.  **Check Default Config Files**: Investigate if the default Qwen CLI configuration files (e.g., in `~/.qwen/`) contain problematic entries.
2.  **Reinstall Qwen CLI**: Completely remove and reinstall Qwen CLI.
    ```bash
    npm uninstall -g @qwen-code/qwen-code
    npm install -g @qwen-code/qwen-code
    ```
3.  **Search Qwen CLI Repo**: Look for related issues or code in the Qwen CLI GitHub repository.

## 2. Proceed with BMAD-MCP Integration

### Action
Assuming the Qwen CLI issue is resolved, proceed with the tasks outlined in `mcp_integration_progress.md`.

### Key Tasks
1.  **Update Documentation**: Revise `PROJECT_SUMMARY.md` based on the actual C4/UML diagrams in the `bmad-api-service` documentation.
2.  **(Optional) Integrate OXYGENT**: Follow the plan in `OXYGENT_MCP_整合實施計劃.md` if this is a project priority.
3.  **Submit Report to Qwen Team**: Translate `qwen_cli_task_kill_issue_report.md` and submit it as a GitHub issue.

### Verification of BMAD Service
Ensure the BMAD API Service is running correctly and can be interacted with:
- Start the service: `node bmad-api-service/server.js`
- Check status: `curl http://localhost:3000/status`
- Run a test dispatch (if configured): Use the `bmad-mcp-plugin` test command or a direct curl request.

Completing these steps will confirm the stability of the environment and allow for smooth continuation of the integration work.

### 7. 完善 MCP CLI 功能

*   **操作**: 
    *   擴充 `mcp-cli.py` 的功能，增加調用已註冊工具的命令 (例如 `mcp-cli.py call-tool <tool_id> --params ...`)。
    *   在 `mcp-cli.py` 中增加與 Qwen CLI / Gemini CLI 交互的命令或腳本，實現從本地 CLI 到 AI CLI 的橋接。
    *   為 `mcp-cli.py` 添加更豐富的輸出格式 (如 JSON, YAML)。
*   **預期**: 擁有一個功能完整的本地命令行工具，可以作為與 MCP 生態系統交互的主要入口之一。
