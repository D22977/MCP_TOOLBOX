#!/usr/bin/env python3
"""
Code Executor Agent Adapter for MCP Toolbox

This adapter integrates an external "CodeExecutorAgent" project with the MCP Toolbox
in a dependency-light way. It provides:

- Installation helper (git clone) to a local `external/code-executor-agent` directory
- Basic status and info methods
- Extension points for starting a local service or running tasks once the repo is available

Notes:
- Please set the correct repository URL for your CodeExecutorAgent. By default, a placeholder
  URL is used; update it if your project lives elsewhere.
- In restricted environments the adapter still loads and reports actionable next steps.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, Any


class CodeExecutorAgentAdapter:
    """MCP Toolbox adapter for integrating a CodeExecutorAgent project.

    Usage example:
        from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
        toolbox = MCPToolboxManager()
        agent = toolbox.load_tool_instance('code_executor_agent')
        print(agent.get_info())

        # Optional: install repo (requires network access and git)
        # agent.install()
    """

    def __init__(self, repo_url: str | None = None, install_root: str | None = None) -> None:
        # Set your real repository here if different
        self.repo_url = repo_url or "https://github.com/evalstate/code-executor-agent"
        # Install under MCP_Toolbox/external/code-executor-agent by default
        self.toolbox_root = Path(__file__).resolve().parents[1]
        self.external_root = self.toolbox_root / "external"
        self.install_dir = Path(install_root) if install_root else (self.external_root / "code-executor-agent")

    # ---------- Discovery & status ----------
    def get_info(self) -> Dict[str, Any]:
        return {
            "name": "Code Executor Agent (adapter)",
            "id": "code_executor_agent",
            "description": "Adapter for integrating a CodeExecutorAgent with MCP Toolbox",
            "repo_url": self.repo_url,
            "install_dir": str(self.install_dir),
            "installed": self.is_installed(),
            "next_steps": self._next_steps(),
        }

    def is_installed(self) -> bool:
        return self.install_dir.exists() and (self.install_dir / ".git").exists()

    def status(self) -> Dict[str, Any]:
        return {
            "installed": self.is_installed(),
            "install_dir": str(self.install_dir),
            "has_git": self._has_git(),
        }

    # ---------- Installation ----------
    def install(self) -> Dict[str, Any]:
        """Clone the CodeExecutorAgent repository into the local external directory.

        Returns a dict with success flag and details. Requires git and network access.
        """
        self.external_root.mkdir(parents=True, exist_ok=True)

        if self.is_installed():
            return {"success": True, "message": "CodeExecutorAgent already installed", "path": str(self.install_dir)}

        if not self._has_git():
            return {"success": False, "message": "git is not available on PATH; please install git"}

        try:
            result = subprocess.run(
                ["git", "clone", self.repo_url, str(self.install_dir)],
                capture_output=True,
                text=True,
                check=False,
            )
            success = result.returncode == 0
            return {
                "success": success,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "path": str(self.install_dir),
            }
        except Exception as e:
            return {"success": False, "message": f"clone failed: {e.__class__.__name__}: {e}"}

    # ---------- Execution hooks (placeholders) ----------
    def start_service(self, *args, **kwargs) -> Dict[str, Any]:
        """Placeholder for starting a local service if the agent provides one."""
        if not self.is_installed():
            return {"success": False, "message": "CodeExecutorAgent not installed; run install() first"}
        return {"success": False, "message": "start_service not implemented – wire to project entrypoint"}

    def run(self, code: str, language: str = "python", **options) -> Dict[str, Any]:
        """Placeholder for invoking code execution via the agent's CLI/API once integrated."""
        if not self.is_installed():
            return {"success": False, "message": "CodeExecutorAgent not installed; run install() first"}
        return {
            "success": False,
            "message": "run() not implemented – integrate with the agent's CLI/API when available",
            "language": language,
            "code_preview": code[:200],
            "options": options,
        }

    # ---------- Internals ----------
    def _has_git(self) -> bool:
        try:
            subprocess.run(["git", "--version"], capture_output=True, text=True, check=False)
            return True
        except Exception:
            return False

    def _next_steps(self) -> list[str]:
        return [
            "Load adapter via MCPToolboxManager().load_tool_instance('code_executor_agent')",
            "Run install() to clone the repo (requires git and network access)",
            "Wire start_service()/run() to the project's actual entrypoints once cloned",
            "If the agent exposes an MCP server, register it in config/mcp_config.json",
        ]


if __name__ == "__main__":
    adapter = CodeExecutorAgentAdapter()
    print("Code Executor Agent Adapter info:\n", adapter.get_info())
    print("Status:\n", adapter.status())
