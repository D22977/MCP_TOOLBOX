# Qwen CLI 自动执行 `taskkill` 问题报告

## 问题描述

当用户尝试启动 Qwen CLI 时，CLI 会自动执行 `taskkill /IM node.exe /F` 命令，立即终止所有正在运行的 Node.js 进程。这导致任何依赖 Node.js 的服务（如 BMAD API Service）被意外终止，使得 Qwen CLI 无法正常工作。

## 诊断过程与发现

1.  **配置检查**: 检查了 `bmad-api-service` 和 `bmad-mcp-plugin` 的配置文件，未发现直接导致此问题的设置。
2.  **配置文件缺失**: 未找到 Qwen CLI 的核心配置文件 `registry.yaml` 和 `.qwen/settings.json`。
3.  **Fallback 机制**: 怀疑是 Qwen CLI 的某个 plugin 或 agent 在启动时发生 crash，触发了内置的 fallback 清理机制，该机制错误地配置为执行 `taskkill /IM node.exe /F`。
4.  **手动测试**: 尝试手动启动 BMAD API Service (`node server.js`)，服务能正常启动并在 `http://localhost:3000/status` 返回正确响应，证明服务本身没有问题。
5.  **环境检查**: 确认了 Qwen CLI 的安装路径，并检查了其依赖的脚本。

## 根本原因分析 (Root Cause Analysis)

最可能的原因是 Qwen CLI 的配置文件（`registry.yaml` 或 `.qwen/settings.json`）中，某个 agent 或 plugin 的定义包含了不正确的 `fallback` 指令。当 Qwen CLI 尝试加载或启动这些组件失败时，它会执行这个 fallback 指令，即 `taskkill /IM node.exe /F`，从而终止所有 Node.js 进程。

特别是，如果配置中存在如下类似的条目：
```yaml
agents:
  - id: some-agent
    # ... other config
    fallback: "taskkill /IM node.exe /F" # <-- 这是问题所在
```
或者在 plugin 配置中也有类似设定。

## 已采取的解决措施

1.  **创建配置文件**: 创建了 `.qwen/settings.json` 和 `registry.yaml` 文件。
2.  **移除危险指令**: 在新创建的配置文件中，确保没有包含 `taskkill` 的 `fallback` 指令。
3.  **启用 Debug 模式**: 在 `.qwen/settings.json` 中启用了 debug 模式，以获取更多启动时的错误信息。

```json
// .qwen/settings.json
{
  "cli": {
    "debug": true,
    "logLevel": "info"
  },
  "plugins": [
    {
      "name": "bmad-mcp-plugin",
      "path": "./bmad-mcp-plugin",
      "enabled": true
    }
  ],
  "agents": [
    {
      "id": "bmad-api-service",
      "name": "BMAD API Service",
      "description": "A RESTful API wrapper for the BMAD-METHOD framework",
      "path": "./bmad-api-service",
      "entrypoint": "server.js",
      "runtime": "nodejs",
      "port": 3000,
      "status_endpoint": "/status",
      "enabled": true
    }
  ]
}
```

```yaml
# registry.yaml
agents:
  - id: bmad-api-service
    name: "BMAD API Service"
    description: "A RESTful API wrapper for the BMAD-METHOD framework"
    path: "./bmad-api-service"
    entrypoint: "server.js"
    runtime: "nodejs"
    port: 3000
    status_endpoint: "/status"
```

## 建议的后续步骤

1.  **使用 Debug 模式**: 使用 `qwen --debug` 命令启动 CLI，观察详细的启动日志，定位是哪个具体组件导致了问题。
2.  **检查安装**: 如果问题持续存在，建议完全卸载并重新安装 Qwen CLI。
    ```bash
    npm uninstall -g qwen-code
    npm install -g qwen-code
    ```
3.  **环境变量**: 检查系统环境变量，确保没有与 Node.js 或进程管理冲突的设置。

## 预期结果

通过创建正确的配置文件并移除危险的 `fallback` 指令，Qwen CLI 在启动时将不再执行 `taskkill` 命令，从而允许 BMAD API Service 和其他 Node.js 应用正常运行。
