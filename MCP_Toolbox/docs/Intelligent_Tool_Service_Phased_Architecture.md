# Intelligent Tool Service: Architecture & Phased Implementation Plan

**Document Version:** 2.0 (Senior Architect/Manager Review)  
**Date:** 2025-08-14  
**Author:** Gemini AI

## 1. Executive Summary

**Vision:** To transform `MCP_Toolbox` from a static collection of scripts into a dynamic, intelligent, and queryable service hub, preparing it for seamless integration with advanced multi-agent systems like CrewAI.

**Proposal:** We will adopt a strategic, three-phased approach. We will first deliver immediate value by building a robust, high-speed **Keyword Search API**. We will then upgrade this service with **LLM-driven semantic search** using `langgraph-bigtool`. Finally, we will establish an **evaluation framework** to measure and tune performance.

**Value Proposition:** This phased approach maximizes immediate utility, mitigates risks associated with LLM dependency, and provides a future-proof, scalable architecture for tool discovery and management.

**Key Risks & Mitigations:**
- **LLM Cost/Latency:** Mitigated by providing a non-LLM search service in Phase 1 as a baseline and fallback. Support for local LLMs (Ollama) will be planned.
- **Search Quality:** Mitigated by creating a quantitative evaluation framework in Phase 3 to compare and tune both keyword and semantic search results.

**Recommendation:** Approve this phased plan. Begin immediately with Phase 1 to deliver a tangible, valuable search tool within the shortest timeframe.

--- 

## 2. Phased Implementation Roadmap

This project will be delivered in three distinct, value-driven phases.

### **Phase 1: Foundational Keyword Search API (Minimum Viable Product)**

*"First, let's build a fast, reliable, and cheap Toyota. Then, we can add the Ferrari engine."*

- **Goal:** Deliver a fast, reliable, and dependency-light tool search API that works *now* without any LLM requirement.
- **Technology:** Python, FastAPI, and a custom weighted-keyword search algorithm.
- **Deliverable:** A running API service with a `/search` endpoint that performs advanced keyword matching on the `project_tools_registry.json`.
- **Immediate Value:** All AI agents gain a standardized, efficient way to discover tools, dramatically improving upon the current state of manual file system exploration.

### **Phase 2: Intelligent Semantic Search Upgrade**

- **Goal:** Enhance the existing API with true semantic understanding, powered by `langgraph-bigtool` and a Large Language Model.
- **Technology:** `langgraph-bigtool`, LangChain, LLM (OpenAI, Ollama, etc.).
- **Deliverable:** A new `/intelligent-search` endpoint. The service will now host a compiled `bigtool` agent, providing superior search results based on user intent rather than just keywords.
- **Value:** The system can now understand conceptual queries (e.g., "How do I visualize data?") and recommend the appropriate tools, making it accessible to a wider range of agents and tasks.

### **Phase 3: Quantitative Evaluation Framework**

- **Goal:** Objectively measure and compare the performance of the keyword search vs. the semantic search to justify the "intelligence" and guide future improvements.
- **Technology:** Pytest, data analysis libraries.
- **Deliverable:** A test suite with a predefined set of queries. The suite will run these queries against both endpoints, score the relevance of the results, and generate a comparison report.
- **Value:** Data-driven decision-making. We can prove the value of the LLM integration and have a baseline for tuning and improving search relevance over time.

--- 

## 3. Target Architecture (C4 Model for Phase 2)

This architecture represents the target state after Phase 2 is complete.

### **C1: System Context**

(Diagram remains the same as the previous plan: AI Agents interact with a central Tool Service Hub.)

### **C2: Containers**

- **Intelligent Tool API Service (FastAPI)**: A single, persistent service that exposes both the keyword (`/search`) and semantic (`/intelligent-search`) endpoints.
- **Tool Registry (`project_tools_registry.json`)**: The data source.
- **LLM Service (External)**: Dependency for the semantic search endpoint.

### **C3: Components (within the API Service)**

- **API Endpoints**: Defines the routes and handles web logic.
- **Keyword Search Component**: Contains the simple, weighted-keyword search logic (for the `/search` endpoint).
- **Intelligent Agent Host**: Contains the full `langgraph-bigtool` setup, including the Tool Adapter, Store, and compiled agent (for the `/intelligent-search` endpoint).

--- 

## 4. Detailed Implementation Steps

### **Phase 1: Foundational Keyword Search API**

1.  **Action 1.1: Setup Service**
    - **Task:** Create directory `MCP_Toolbox/services/tool_search_api`. Create `requirements.txt` with `fastapi` and `uvicorn`.

2.  **Action 1.2: Implement Keyword Search Logic**
    - **Task:** Create `search_logic.py`. Write a function `keyword_search(query, tools)` that iterates through the tools, assigning a higher weight to matches in the `name` field than in the `description` and returning a sorted list.

3.  **Action 1.3: Implement API**
    - **Task:** Create `main.py`. Implement the FastAPI app and the `/search` endpoint, which will call the `keyword_search` function.

4.  **Action 1.4: Document & Register**
    - **Task:** Write a `README.md` for the new service. Add the service itself to the `project_tools_registry.json`.

### **Phase 2: Intelligent Semantic Search Upgrade**

1.  **Action 2.1: Implement Tool Adapter**
    - **Task:** Create `tool_adapter.py`. Write a function to convert the JSON tool definitions into `langchain_core.tools.StructuredTool` objects.

2.  **Action 2.2: Implement Agent Host**
    - **Task:** Create `agent_host.py`. This will contain the class that initializes the LLM, embeddings, `InMemoryStore`, indexes the adapted tools, and compiles the `langgraph-bigtool` agent.

3.  **Action 2.3: Add New API Endpoint**
    - **Task:** In `main.py`, add the `/intelligent-search` endpoint. This endpoint will call the Agent Host to get a response from the compiled agent.

### **Current Blocking Issue: Dynamic Port Management**

*Problem:* The `tool_search_api` service currently hardcodes its port (8000) in its `start_command` within `project_tools_registry.json` and `main.py`. This conflicts with the `workspace`'s multi-agent system, which uses a dynamic port rotation system. The service fails to start due to port conflicts.

*Solution:* The service needs to dynamically obtain or be assigned a port from the `workspace`'s port management system. This requires integration with the `workspace`'s existing port allocation mechanism.

*Next Step:* Guidance is required from the user on how the `workspace`'s port rotation system works and how to integrate our service with it. This is a critical blocking issue for Phase 2 completion.

### **Phase 3: Quantitative Evaluation Framework**

1.  **Action 3.1: Define Test Cases**
    - **Task:** Create a `tests/evaluation_queries.json` file containing a list of diverse queries and the expected `tool_id` for each.

2.  **Action 3.2: Implement Evaluation Script**
    - **Task:** Create `tests/evaluate_search.py`. This script will:
        1.  Load the test queries.
        2.  Call both the `/search` and `/intelligent-search` endpoints for each query.
        3.  Compare the results against the expected tool_id.
        4.  Calculate and print a final score for both search methods (e.g., "Keyword Search Accuracy: 75%", "Semantic Search Accuracy: 92%").