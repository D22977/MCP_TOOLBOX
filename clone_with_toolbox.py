import sys
sys.path.append('c:\\dev')
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

def main():
    """使用 MCP 工具箱來克隆 CrewAI 儲存庫"""
    print("🔧 初始化 MCP 工具箱管理器...")
    toolbox = MCPToolboxManager()
    
    print("🚀 獲取 Git MCP 工具...")
    git_handler = toolbox.load_tool_instance('git')
    
    if not git_handler:
        print("❌ 無法載入 Git MCP 工具。")
        return
        
    repo_url = "https://github.com/rawveg/ollama-mcp.git"
    local_path = "MCP_Toolbox/tools/ollama_mcp"
    
    print(f"🔄 正在使用 MCP 工具克隆 {repo_url} 到 {local_path}...")
    result = git_handler("clone", repo_url, local_path)
    
    if result.returncode == 0:
        print("✅ CrewAI 儲存庫已成功克隆！")
        print(result.stdout)
    else:
        print("❌ 克隆失敗。")
        print(result.stderr)

if __name__ == "__main__":
    main()