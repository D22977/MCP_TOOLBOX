# Qwen Code

Qwen Code is an open-source AI agent that brings the power of Qwen directly into your terminal. It provides lightweight access to Qwen, giving you the most direct path from your prompt to our model.

## 🚀 Why Qwen Code?

- **🎯 Free tier**: 60 requests/min and 1,000 requests/day with personal account
- **🧠 Powerful Qwen**: Access to large token context window
- **🔧 Built-in tools**: File operations, shell commands, web fetching
- **🔌 Extensible**: MCP (Model Context Protocol) support for custom integrations
- **💻 Terminal-first**: Designed for developers who live in the command line
- **🛡️ Open source**: Apache 2.0 licensed

## 📦 Installation

### Quick Install

#### Run instantly with npx

```bash
# Using npx (no installation required)
npx https://github.com/your-username/qwen-code
```

#### Install globally with npm

```bash
npm install -g @your-username/qwen-code
```

#### Install globally with Homebrew (macOS/Linux)

```bash
brew install qwen-code
```

#### System Requirements

- Node.js version 20 or higher
- macOS, Linux, or Windows

## 📋 Key Features

### Code Understanding & Generation

- Query and edit large codebases
- Generate new apps from specifications
- Debug issues and troubleshoot with natural language

### Automation & Integration

- Automate operational tasks
- Use MCP servers to connect new capabilities
- Run non-interactively in scripts for workflow automation

### Advanced Capabilities

- Conversation checkpointing to save and resume complex sessions
- Custom context files (QWEN.md) to tailor behavior for your projects

### Integration

Integrate Qwen Code directly into your workflows:

- **Code Reviews**: Automated code review with contextual feedback and suggestions
- **Issue Triage**: Automated labeling and prioritization of issues based on content analysis
- **On-demand Assistance**: Mention `@qwen-code` in issues and pull requests for help with debugging, explanations, or task delegation
- **Custom Workflows**: Build automated, scheduled and on-demand workflows tailored to your team's needs

## 🔐 Authentication Options

Choose the authentication method that best fits your needs:

### Option 1: OAuth login (Using your Account)

**✨ Best for:** Individual developers.

**Benefits:**
- **Free tier**: 60 requests/min and 1,000 requests/day
- **No API key management** - just sign in with your account
- **Automatic updates** to latest models

#### Start Qwen Code, then choose OAuth and follow the browser authentication flow when prompted

```bash
qwen
```

### Option 2: API Key

**✨ Best for:** Developers who need specific model control or paid tier access

**Benefits:**
- **Model selection**: Choose specific models
- **Usage-based billing**: Upgrade for higher limits when needed

```bash
# Get your key from the provider
export QWEN_API_KEY="YOUR_API_KEY"
qwen
```

## 🚀 Getting Started

### Basic Usage

#### Start in current directory

```bash
qwen
```

#### Include multiple directories

```bash
qwen --include-directories ../lib,../docs
```

#### Use specific model

```bash
qwen -m qwen-model-name
```

#### Non-interactive mode for scripts

```bash
qwen -p "Explain the architecture of this codebase"
```

### Quick Examples

#### Start a new project

```bash
cd new-project/
qwen
> Write me a simple web server in Node.js
```

#### Analyze existing code

```bash
git clone https://github.com/your-username/your-project
cd your-project
qwen
> Give me a summary of the main components of this project
```

## 📚 Documentation

### Getting Started
- [**Quickstart Guide**](./docs/cli/index.md) - Get up and running quickly
- [**Authentication Setup**](./docs/cli/authentication.md) - Detailed auth configuration
- [**Configuration Guide**](./docs/cli/configuration.md) - Settings and customization
- [**Keyboard Shortcuts**](./docs/keyboard-shortcuts.md) - Productivity tips

### Core Features
- [**Commands Reference**](./docs/cli/commands.md) - All slash commands (`/help`, `/chat`, `/mcp`, etc.)
- [**Checkpointing**](./docs/checkpointing.md) - Save and resume conversations
- [**Memory Management**](./docs/tools/memory.md) - Using QWEN.md context files
- [**Token Caching**](./docs/cli/token-caching.md) - Optimize token usage

### Tools & Extensions
- [**Built-in Tools Overview**](./docs/tools/index.md)
  - [File System Operations](./docs/tools/file-system.md)
  - [Shell Commands](./docs/tools/shell.md)
  - [Web Fetch & Search](./docs/tools/web-fetch.md)
  - [Multi-file Operations](./docs/tools/multi-file.md)
- [**MCP Server Integration**](./docs/tools/mcp-server.md) - Extend with custom tools
- [**Custom Extensions**](./docs/extension.md) - Build your own commands

### Advanced Topics
- [**Architecture Overview**](./docs/architecture.md) - How Qwen Code works
- [**IDE Integration**](./docs/ide-integration.md) - VS Code companion
- [**Sandboxing & Security**](./docs/sandbox.md) - Safe execution environments
- [**Deployment**](./docs/deployment.md) - System-wide config
- [**Telemetry & Monitoring**](./docs/telemetry.md) - Usage tracking
- [**Tools API Development**](./docs/core/tools-api.md) - Create custom tools

### Configuration & Customization
- [**Settings Reference**](./docs/cli/configuration.md) - All configuration options
- [**Theme Customization**](./docs/cli/themes.md) - Visual customization
- [**.qwen Directory**](./docs/qwen-ignore.md) - Project-specific settings
- [**Environment Variables**](./docs/cli/configuration.md#environment-variables)

### Troubleshooting & Support
- [**Troubleshooting Guide**](./docs/troubleshooting.md) - Common issues and solutions
- [**FAQ**](./docs/troubleshooting.md#frequently-asked-questions) - Quick answers
- Use `/bug` command to report issues directly from the CLI

### Using MCP Servers

Configure MCP servers in `~/.qwen/settings.json` to extend Qwen Code with custom tools:

```text
> @github List my open pull requests
> @slack Send a summary of today's commits to #dev channel
> @database Run a query to find inactive users
```

See the [MCP Server Integration guide](./docs/tools/mcp-server.md) for setup instructions.

## 🤝 Contributing

We welcome contributions! Qwen Code is fully open source (Apache 2.0), and we encourage the community to:
- Report bugs and suggest features
- Improve documentation
- Submit code improvements
- Share your MCP servers and extensions

See our [Contributing Guide](./CONTRIBUTING.md) for development setup, coding standards, and how to submit pull requests.

## 📖 Resources

- **[NPM Package](https://www.npmjs.com/package/@your-username/qwen-code)** - Package registry
- **[GitHub Issues](https://github.com/your-username/qwen-code/issues)** - Report bugs or request features
- **[Security Advisories](https://github.com/your-username/qwen-code/security/advisories)** - Security updates

### Uninstall

See the [Uninstall Guide](docs/Uninstall.md) for removal instructions.

## 📄 Legal

- **License**: [Apache License 2.0](LICENSE)
- **Terms of Service**: [Terms & Privacy](./docs/tos-privacy.md)
- **Security**: [Security Policy](SECURITY.md)

---

Built with ❤️ by the open source community