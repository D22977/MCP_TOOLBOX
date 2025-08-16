import os
import uuid
from typing import Dict

# LangChain and LangGraph imports
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings # MODIFIED IMPORT
from langchain_core.tools import BaseTool
from langgraph.store.memory import InMemoryStore

# BigTool import
from langgraph_bigtool import create_agent

# Local module import
from .tool_adapter import load_and_adapt_tools

class AgentHost:
    """
    Manages the lifecycle of the langgraph-bigtool agent, including setup,
    tool indexing, and query invocation.
    """
    def __init__(self, registry_path: str):
        """
        Initializes the entire agent stack.
        Requires GOOGLE_API_KEY environment variable to be set.
        """
        print("Initializing AgentHost...")
        self._check_api_key()

        # 1. Initialize models
        print("  - Initializing LLM and Embeddings models...")
        self.llm = ChatGoogleGenerativeAI(model="gemini-pro") # MODIFIED LLM INIT
        self.embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001") # MODIFIED EMBEDDINGS INIT

        # 2. Load and adapt tools from our custom registry
        print(f"  - Loading and adapting tools from {registry_path}...")
        self.tool_registry: Dict[str, BaseTool] = load_and_adapt_tools(registry_path)
        print(f"  - {len(self.tool_registry)} tools adapted.")

        # 3. Setup the InMemoryStore for semantic search
        print("  - Setting up InMemoryStore for tool indexing...")
        self.store = InMemoryStore(
            index={"embed": self.embeddings, "dims": 768, "fields": ["description"]}
        ) # DIMS MIGHT NEED ADJUSTMENT FOR GEMINI EMBEDDINGS
        self._index_tools()

        # 4. Create and compile the agent
        print("  - Creating and compiling the langgraph-bigtool agent...")
        builder = create_agent(self.llm, self.tool_registry)
        self.agent = builder.compile(store=self.store)
        print("AgentHost initialized successfully.")

    def _check_api_key(self):
        """Checks for the presence of the Google API key."""
        if not os.environ.get("GOOGLE_API_KEY"):
            raise ValueError(
                "GOOGLE_API_KEY environment variable not set. " # MODIFIED ERROR MESSAGE
                "This is required to initialize the LLM and Embeddings models."
            )

    def _index_tools(self):
        """Indexes all adapted tools into the store for semantic search."""
        print(f"  - Indexing {len(self.tool_registry)} tools...")
        for tool_id, tool in self.tool_registry.items():
            self.store.put(
                ("tools",), # Default namespace prefix
                tool_id,
                {
                    "description": f"{tool.name}: {tool.description}",
                },
            )
        print("  - Indexing complete.")

    def search(self, query: str) -> str:
        """
        Invokes the agent with a search query and returns the final answer.
        """
        print(f"\nInvoking agent with query: '{query}'...")
        final_answer = "No answer found."
        # The agent streams updates. We need to process them to get the final response.
        for step in self.agent.stream(
            {"messages": query},
            stream_mode="updates",
        ):
            for _, update in step.items():
                for message in update.get("messages", []):
                    if message.content and isinstance(message.content, str):
                        # The final message from the AI is what we want
                        final_answer = message.content
                        message.pretty_print()
        
        return final_answer

if __name__ == '__main__':
    # This is a simple test run for the AgentHost.
    # It requires the GOOGLE_API_KEY to be set in the environment.
    print("--- AgentHost Test Run ---")
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Skipping test run: GOOGLE_API_KEY is not set.")
        print("Please set the environment variable to run this test.")
    else:
        current_dir = os.path.dirname(__file__)
        registry_file = os.path.abspath(os.path.join(current_dir, '..', '..', 'data', 'project_tools_registry.json'))
        
        try:
            host = AgentHost(registry_path=registry_file)
            response = host.search("How do I find a tool to check a database?")
            print("\n--- Final Answer ---")
            print(response)
        except Exception as e:
            print(f"An error occurred during the test run: {e}")
    print("------------------------")