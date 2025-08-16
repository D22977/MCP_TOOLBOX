import os
from pathlib import Path

from MCP_Toolbox.tools.fast_agent_adapter import FastAgentAdapter


def test_fast_agent_info_structure():
    adapter = FastAgentAdapter()
    info = adapter.get_info()
    assert info["id"] == "fast_agent"
    assert info["repo_url"].endswith("evalstate/fast-agent")
    assert isinstance(info["installed"], bool)
    assert Path(info["install_dir"]).name == "fast-agent"
    assert isinstance(info["next_steps"], list)


def test_fast_agent_status_keys():
    adapter = FastAgentAdapter()
    status = adapter.status()
    assert "installed" in status
    assert "install_dir" in status
    assert "has_git" in status
