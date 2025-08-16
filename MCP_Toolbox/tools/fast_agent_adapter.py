#!/usr/bin/env python3
"""
Fast Agent Adapter for MCP Toolbox

This adapter integrates the external repository `evalstate/fast-agent` with the MCP Toolbox
in a safe, dependency-light way. It provides:

- Installation helper (git clone) to a local `external/fast-agent` directory
- Basic status and info methods
- Extension points for starting a local service or running tasks once the repo is available

Note: Network access is required to clone the remote repository; in restricted
environments the adapter will still load and report actionable next steps.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional


class FastAgentAdapter:
    """MCP Toolbox adapter for the external `fast-agent` project.

    Usage example:
        from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager
        toolbox = MCPToolboxManager()
        fast = toolbox.load_tool_instance('fast_agent')
        print(fast.get_info())

        # Optional: install repo (requires network access and git)
        # fast.install()
    """

    def __init__(self, repo_url: str | None = None, install_root: str | None = None) -> None:
        self.repo_url = repo_url or "https://github.com/evalstate/fast-agent"
        # Install under MCP_Toolbox/external/fast-agent
        self.toolbox_root = Path(__file__).resolve().parents[1]
        self.external_root = self.toolbox_root / "external"
        self.install_dir = Path(install_root) if install_root else (self.external_root / "fast-agent")

    # ---------- Discovery & status ----------
    def get_info(self) -> Dict[str, Any]:
        return {
            "name": "Fast Agent (adapter)",
            "id": "fast_agent",
            "description": "Adapter for integrating evalstate/fast-agent with MCP Toolbox",
            "repo_url": self.repo_url,
            "install_dir": str(self.install_dir),
            "installed": self.is_installed(),
            "next_steps": self._next_steps()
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
        """Clone the fast-agent repository into the local external directory.

        Returns a dict with success flag and details. Requires git and network access.
        """
        self.external_root.mkdir(parents=True, exist_ok=True)

        if self.is_installed():
            return {"success": True, "message": "fast-agent already installed", "path": str(self.install_dir)}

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
        """Placeholder for starting a fast-agent service locally.

        You can extend this to run `uvicorn`/`fastapi`/CLI from the cloned repo if provided.
        """
        if not self.is_installed():
            return {"success": False, "message": "fast-agent not installed; run install() first"}
        # Implement project-specific startup here when details are available
        return {"success": False, "message": "start_service not implemented – please wire to the project entrypoint"}

    def run(self, prompt: str, **options) -> Dict[str, Any]:
        """Placeholder for invoking fast-agent on a prompt.

        This adapter does not embed the project; once installed, you can integrate
        by importing the project entrypoints or spawning a process here.
        """
        if not self.is_installed():
            return {"success": False, "message": "fast-agent not installed; run install() first"}
        return {
            "success": False,
            "message": "run() not implemented – integrate with fast-agent's CLI/API when available",
            "prompt": prompt,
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
        steps = [
            "Load adapter via MCPToolboxManager().load_tool_instance('fast_agent')",
            "Run install() to clone the repo (requires git and network access)",
            "Wire start_service()/run() to fast-agent's actual entrypoints once cloned",
            "If fast-agent exposes an MCP server, register it in config/mcp_config.json",
        ]
        return steps


if __name__ == "__main__":
    adapter = FastAgentAdapter()
    print("Fast Agent Adapter info:\n", adapter.get_info())
    print("Status:\n", adapter.status())
