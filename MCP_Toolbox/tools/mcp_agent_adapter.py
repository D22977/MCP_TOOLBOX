#!/usr/bin/env python3
"""
MCP Agent Adapter for MCP Toolbox

Adapter for integrating the external repository `lastmile-ai/mcp-agent` with the MCP Toolbox.
It provides:
- Discovery/info/status methods
- Installation helper to clone the repo under `MCP_Toolbox/external/mcp-agent`
- Placeholders to start a service or run the agent when the repo is available

This adapter is dependency-light and works in restricted environments; it will report
next steps even if network access is unavailable.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, Any


class McpAgentAdapter:
    """MCP Toolbox adapter for `lastmile-ai/mcp-agent`.

    Example:
        from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
        mgr = MCPToolboxManager()
        agent = mgr.load_tool_instance('mcp_agent')
        print(agent.get_info())

        # Optional install (requires git + network)
        # agent.install()
    """

    def __init__(self, repo_url: str | None = None, install_root: str | None = None) -> None:
        self.repo_url = repo_url or "https://github.com/lastmile-ai/mcp-agent"
        self.toolbox_root = Path(__file__).resolve().parents[1]
        self.external_root = self.toolbox_root / "external"
        self.install_dir = Path(install_root) if install_root else (self.external_root / "mcp-agent")

    # -------- Info & status --------
    def get_info(self) -> Dict[str, Any]:
        return {
            "name": "lastmile-ai/mcp-agent (adapter)",
            "id": "mcp_agent",
            "description": "Adapter for integrating lastmile-ai/mcp-agent with MCP Toolbox",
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

    # -------- Install --------
    def install(self) -> Dict[str, Any]:
        self.external_root.mkdir(parents=True, exist_ok=True)

        if self.is_installed():
            return {"success": True, "message": "mcp-agent already installed", "path": str(self.install_dir)}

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

    # -------- Execution hooks (placeholders) --------
    def start_service(self, *args, **kwargs) -> Dict[str, Any]:
        if not self.is_installed():
            return {"success": False, "message": "mcp-agent not installed; run install() first"}
        return {"success": False, "message": "start_service not implemented – wire to the project's entrypoint"}

    def run(self, *args, **kwargs) -> Dict[str, Any]:
        if not self.is_installed():
            return {"success": False, "message": "mcp-agent not installed; run install() first"}
        return {"success": False, "message": "run() not implemented – integrate with CLI/API when available"}

    # -------- Internals --------
    def _has_git(self) -> bool:
        try:
            subprocess.run(["git", "--version"], capture_output=True, text=True, check=False)
            return True
        except Exception:
            return False

    def _next_steps(self) -> list[str]:
        return [
            "Load via MCPToolboxManager().load_tool_instance('mcp_agent')",
            "Optionally call install() to clone the repo",
            "Wire start_service()/run() to actual entrypoints after cloning",
            "If an MCP server is exposed, register it under config/mcp_config.json",
        ]


if __name__ == "__main__":
    adapter = McpAgentAdapter()
    print("MCP Agent Adapter info:\n", adapter.get_info())
    print("Status:\n", adapter.status())
