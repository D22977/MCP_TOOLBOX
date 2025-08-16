#!/usr/bin/env python3
"""
MCP CrewAI 系統
將 CrewAI 封裝為一個符合 MCP 規範的系統工具
"""

from crewai import Agent, Task, Crew, Process
from MCP_Toolbox.core.mcp_llm import MCP_LLM
from MCP_Toolbox.core.mcp_toolbox_manager import MCPToolboxManager

class MCPCrewAISystem:
    """MCP CrewAI 系統工具"""

    def __init__(self):
        self.crews = {}
        self.llm = None
        self.toolbox = MCPToolboxManager()
        self.db_manager = self.toolbox.load_tool_instance('database_manager')

    def setup_crew(self, crew_id: str, agents_config: list, tasks_config: list, llm: MCP_LLM) -> bool:
        """
        設置一個新的 Crew
        :param crew_id: Crew 的唯一標識符
        :param agents_config: 智體配置列表
        :param tasks_config: 任務配置列表
        :param llm: 要使用的 MCP_LLM 實例
        """
        try:
            self.llm = llm
            for config in agents_config:
                config['llm'] = self.llm
            agents = [Agent(**config) for config in agents_config]
            tasks = [Task(**config, agent=next(a for a in agents if a.role == config['agent_role'])) for config in tasks_config]
            
            self.crews[crew_id] = Crew(
                agents=agents,
                tasks=tasks,
                process=Process.sequential,
                verbose=True
            )
            return True
        except Exception as e:
            print(f"❌ 設置 Crew '{crew_id}' 失敗: {e}")
            return False

    def kickoff_crew(self, crew_id: str) -> any:
        """
        啟動一個指定的 Crew
        :param crew_id: 要啟動的 Crew 的 ID
        """
        if crew_id not in self.crews:
            return f"❌ Crew '{crew_id}' 不存在。"
            
        crew = self.crews[crew_id]
        print(f"🚀 正在啟動 Crew '{crew_id}'...")
        result = crew.kickoff()
        print(f"✅ Crew '{crew_id}' 已完成！")
        return result

    def list_agents(self, crew_id: str) -> list:
        """
        列出一個指定 Crew 中的所有智體
        :param crew_id: Crew 的 ID
        """
        if crew_id not in self.crews:
            return []
        
        return [agent.role for agent in self.crews[crew_id].agents]
