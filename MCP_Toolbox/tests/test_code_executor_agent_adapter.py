from pathlib import Path

from MCP_Toolbox.tools.code_executor_agent_adapter import CodeExecutorAgentAdapter


def test_code_executor_info_structure():
    adapter = CodeExecutorAgentAdapter()
    info = adapter.get_info()
    assert info["id"] == "code_executor_agent"
    assert "code-executor-agent" in info["install_dir"]
    assert info["repo_url"].startswith("https://github.com/")


def test_code_executor_status_keys():
    adapter = CodeExecutorAgentAdapter()
    status = adapter.status()
    assert "installed" in status
    assert "install_dir" in status
    assert "has_git" in status
