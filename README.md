# Tool-Using Research Agent

A Python research agent that answers questions by choosing between two distinct tools (`web_search` and `fetch_page_excerpt`), enforces a hard step limit, keeps every claim traceable to a fetched source URL, and handles tool failures or empty results gracefully.

## Walkthrough Video
Watch the recorded demo and code walkthrough here: [Tool-Using Research Agent Walkthrough](https://drive.google.com/file/d/1SebsrBbKuFFIsj2nzjqIOdvdG53vaIdr/view?usp=drive_link)

## How It Meets the Assessment Criteria
1. **At least two distinct tools**:
   - `web_search(query, max_results)` — searches the live web via `ddgs` and returns titles, URLs, and snippets.
   - `fetch_page_excerpt(url, max_chars)` — fetches and strips HTML from a specific HTTP/HTTPS URL so the agent can verify claims directly from source pages.
2. **Hard step limit**: `MAX_STEPS = 6` caps the loop in `run_research_agent()` so the agent can never loop indefinitely.
3. **Every claim traceable to a fetched source**: Every tool response returns structured source URLs, the system prompt enforces inline `[URL]` citations plus a final `Sources` list, and a per-run `ResearchSession` instance tracks `searched_urls` and `fetched_urls`.
4. **Graceful failure handling**: Both tools wrap network/parsing calls in `try/except`, validate inputs (e.g., URL scheme), and return structured error dicts (`{"ok": False, "error": ...}`) instead of crashing when a call fails or returns nothing.

## Setup
1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY` from Google AI Studio.

## Run
```bash
python agent.py
```
Enter a research question when prompted. The terminal prints the step count, tool calls made, cited answer, and the verified URLs retrieved during the session.

---

## Example Runs

### Example Run 1: Compare LangGraph, MCP, and CrewAI for production tool-using

```text
Research question: Compare LangGraph, MCP, and CrewAI for production tool-using
[Step 1/6]
```

When evaluating **LangGraph**, **CrewAI** and **MCP (Model Context Protocol)** for *production tool-using* architectures, it is vital to first understand that they are not strictly apples-to-apples alternatives. Instead, **LangGraph and CrewAI are agent orchestration frameworks**, whereas **MCP is an open integration protocol** (created by Anthropic) designed to standardize how AI applications connect to external tools and data sources [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks].

In modern production environments, they are frequently used together (e.g., using MCP to supply standardized tools to a LangGraph or CrewAI agent). However, when looking at them through the lens of tool execution, governance, scalability, and design, each approaches production-grade tool-using differently.

#### 1. High-Level Overview
- **LangGraph:** A graph-based orchestration framework designed for building stateful, highly controlled, and complex multi-agent workflows [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks]. It treats application logic as a graph of nodes and edges, offering unmatched fine-grained control over loops, branches, checkpoints, and human-in-the-loop interventions.
- **CrewAI:** A framework focused on role-based multi-agent collaboration and structured workflows ("crews" and "flows") [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks, appventurez.com/blog/langgraph-vs-crewai]. It abstracts away much of the underlying boilerplate, making it fast to spin up teams of agents that divide and conquer tasks using tools.
- **MCP (Model Context Protocol):** A protocol/standard rather than an orchestration engine [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks]. MCP solves the *N × M integration problem* (connecting N LLM apps to M tools) by providing a universal client-server specification for exposing tools, prompts, and resources safely.

#### 2. Deep Dive: Production Tool-Using Capabilities

**A. Tool Integration & Ecosystem**
- **LangGraph:** Native to the LangChain ecosystem, but framework-agnostic enough to run custom Python functions, APIs, or LangChain tools. It relies on standard tool-calling APIs provided by LLM vendors (OpenAI, Anthropic, etc.).
- **CrewAI:** Offers rapid integration with popular tool ecosystems (e.g., Composio, LangChain tools, custom Python functions). Agents are assigned specific tools based on their "role" and backstories, helping constrain what tools an agent attempts to use.
- **MCP:** **The gold standard for tool connectivity.** Instead of writing custom API wrappers for every new database, browser automation tool (like Playwright), or enterprise app (like GitHub/Jira), developers write or use standard MCP servers. Agents running via an MCP client can dynamically discover available tools, schemas, and resource contexts securely.

**B. State Management, Persistence, & Error Handling**
- **LangGraph:** Excels in production state management. It features built-in **checkpointing** and durable execution. If a tool call fails, times out, or requires human approval midway, LangGraph can pause execution, persist state to a database (PostgreSQL, Redis, etc.), and resume or "time-travel" back to a previous state safely.
- **CrewAI:** Manages state across multi-agent steps and flows, with newer versions supporting improved streaming and error handling [appventurez.com/blog/langgraph-vs-crewai]. However, handling deep, stateful recovery from mid-execution tool failures is less granular out-of-the-box compared to graph checkpointers.
- **MCP:** Focuses purely on the protocol layer for the session. It handles the JSON-RPC message passing between the host application (client) and the tool provider (server), leaving the broader workflow state management to whatever orchestration framework wraps it.

**C. Security, Governance, and Human-in-the-Loop (HITL)**
- **LangGraph:** Production-ready for HITL. You can structurally define interrupt points before a critical tool executes (e.g., executing a database write or sending an email), wait for human authorization via UI, and proceed.
- **CrewAI:** Supports human-in-the-loop and approval flows for tasks [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks], enabling users to review agent actions before tool execution.
- **MCP:** Built with security fundamentally in mind. MCP utilizes **host-mediated security**, meaning the client application controls what the LLM can access. Servers run locally or in isolated environments, and security scopes, OAuth2, and fine-grained access control can be enforced at the protocol boundary rather than relying blindly on the LLM prompt.

#### 3. Comparison Matrix for Production Tool-Use

| Feature / Dimension | LangGraph | CrewAI | MCP (Model Context Protocol) |
| :--- | :--- | :--- | :--- |
| **Primary Role** | Stateful Workflow Orchestration | Role-Based Multi-Agent Framework | Standardized Protocol for Tools & Data [efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks] |
| **Tool Execution Paradigm** | Defined as Python functions / LangChain tools bound to graph nodes. | Assigned to agents based on role/backstory definitions. | Exposed dynamically via standardized MCP servers and JSON-RPC. |
| **Fault Tolerance & Recovery** | **Exceptional:** Native checkpointers allow pausing, retrying, and state rollbacks. | Moderate; handles agent handoffs and flow execution gracefully. | N/A (Relies on host application/framework for error handling). |
| **Security & Sandboxing** | Relies on custom guardrails or framework wrappers around tool code. | Relies on task guardrails and agent definition boundaries. | **Strong:** Host-mediated security, isolated server boundaries, protocol-level controls. |
| **Learning Curve** | **Steep:** Requires thinking in states, nodes, and edges. | **Low to Moderate:** Intuitive role-based pythonic abstractions. | **Moderate:** Easy to consume existing servers, requires setup to build custom servers. |
| **Ecosystem Maturity** | High enterprise adoption [aitoolanalysis.com/ai-agent-frameworks/], heavy production track record. | Rapidly growing, popular for rapid prototyping and business automation. | Rapidly becoming the industry standard for tool/context connectivity. |

#### 4. Which Should You Choose? (Production Verdict)
In modern production architectures, **you rarely have to pick just one framework because MCP integrates directly into frameworks like LangGraph and CrewAI.**
- **Choose LangGraph** if you are building complex, high-reliability enterprise applications where **deterministic control, robust error recovery, precise state checkpointing, and strict human-in-the-loop approval gates** are non-negotiable.
- **Choose CrewAI** if your use case relies heavily on **collaborative multi-agent personas** (e.g., a researcher agent handing off data to a writer agent) and you want to spin up complex workflows quickly with clean, role-based definitions.
- **Adopt MCP** regardless of your framework choice if you want to avoid writing bespoke tool integrations. By standardizing your enterprise databases, internal microservices, and third-party utilities into **MCP servers**, any agent framework (LangGraph, CrewAI, or custom code) can instantly and securely leverage them.

**Verified URLs fetched in this session (1):**
- https://efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks/

**Search result URLs discovered (5):**
- https://aitoolanalysis.com/ai-agent-frameworks/
- https://efektif.io/2025/09/10/langgraph-vs-crewai-vs-mcp-comparing-top-ai-agent-orchestration-frameworks-and-protocols-for-2025/
- https://mobcoder.ai/blog/agentic-ai-frameworks
- https://www.appventurez.com/blog/langgraph-vs-crewai
- https://www.datacamp.com/tutorial/crewai-vs-langgraph-vs-autogen

---

### Example Run 2: Docker vs. virtual machines for deploying Python web apps (official docs)

```text
Research question: Docker vs. virtual machines for deploying Python web apps (official docs)
[Step 1/6]
```

When deploying Python web applications (such as those built with Django, Flask, or FastAPI), choosing between **Docker containers** and **Virtual Machines (VMs)** comes down to architecture, resource efficiency, portability, and isolation requirements.

Based on standard architectural patterns and official documentation principles from container and cloud providers (such as Docker and AWS/Microsoft cloud docs), here is how they compare for Python web apps:

#### 1. Architecture and Resource Overhead
- **Virtual Machines (VMs):**
  - **How they work:** Emulate a physical computer complete with its own virtual hardware, CPU, memory, and a full guest **Operating System (OS)** (e.g., Ubuntu, CentOS, Windows Server).
  - **Python App Impact:** Every VM requires enough RAM and CPU just to boot and maintain its own OS kernel and background system services. Running multiple Python web apps on separate VMs means duplicating the OS footprint multiple times.
- **Docker Containers:**
  - **How they work:** Virtualize at the *operating system level*, rather than hardware. Containers share the host machine’s OS kernel and isolate the application user-space.
  - **Python App Impact:** A Docker container for a Python web app contains *only* the Python runtime, your application code, system-level dependencies, and python packages (installed via `pip`). Because they skip the guest OS layer, they have a tiny footprint, start up in seconds, and use significantly less memory and CPU.

#### 2. Dependency Management for Python
Python web applications rely heavily on interpreter versions and package dependencies (`pip`, `venv`, `poetry`).
- **In a Virtual Machine:**
  - You typically provision a base OS, install a system-wide or user-specific Python version, and set up a Python virtual environment (`venv`) or use a process manager (like Gunicorn/Uvicorn managed by systemd).
  - *Drawdown:* If you host multiple apps on one VM, managing conflicting Python versions (e.g., Python 3.10 vs 3.12) can become difficult.
- **In Docker:**
  - Docker encapsulates the *entire* user-space environment. Your `Dockerfile` specifies the exact base image (e.g., `python:3.11-slim`), copies your `requirements.txt` or `pyproject.toml`, and installs dependencies.
  - *Benefit:* Total environment parity. The exact Python runtime, C-libraries (like `libpq` for PostgreSQL), and environment variables that run on your local laptop will run identically in staging and production.

#### 3. Portability and Deployment Workflow
- **Docker:**
  - Packages the Python app into an immutable **image**. This image can be pushed to a container registry (like Docker Hub, AWS ECR, or GitHub Packages) and run reliably on *any* infrastructure that supports Docker (AWS ECS, Kubernetes, Azure Container Instances, or a bare-metal cloud server).
  - Eliminates the "it works on my machine" problem entirely.
- **Virtual Machines:**
  - Deployment usually involves configuration management tools (like Ansible, Terraform, or manual SSH scripts) to provision the server, install packages, and pull code.
  - Moving a VM state or migrating to a different cloud provider can be cumbersome due to custom disk images and OS-specific configurations.

#### 4. Security and Isolation
- **Virtual Machines:**
  - Provide **strong hardware-level isolation**. If a Python web app is compromised and an attacker manages to break out of the application layer, they are trapped inside the guest OS. They would still need to break the hypervisor to affect other tenants or the host.
- **Docker Containers:**
  - Provide **process-level isolation** via Linux namespaces and cgroups. While generally secure and heavily used in production, containers share the host kernel. A severe kernel exploit could theoretically impact the host or other containers (though best practices—like running non-root users and using read-only filesystems—mitigate this).

#### Summary: When to Use Which?

| Feature | Docker Containers | Virtual Machines |
| :--- | :--- | :--- |
| **Best For** | Microservices, modern cloud-native Python web apps, rapid scaling. | Monolithic apps, legacy software, strict multi-tenant regulatory compliance requiring hypervisor isolation. |
| **Startup Time** | Seconds | Minutes |
| **Resource Efficiency** | High (shares host kernel) | Low (runs full guest OS) |
| **Scaling** | Fast horizontal scaling (via Kubernetes, ECS, etc.) | Slower (requires provisioning full instances) |

**Recommendation for Python Web Apps:** For the vast majority of modern Python web apps (Django/Flask/FastAPI), **Docker** is the preferred standard. It provides lightweight packaging, seamless dependency management for Python runtimes, and effortless cloud scaling. VMs are typically only chosen if mandated by strict security/compliance policies or when managing legacy infrastructure that cannot run containers.

> Note: No URLs were successfully fetched during this session.

**Search result URLs discovered (8):**
- https://aws.amazon.com/compare/the-difference-between-docker-vm/
- https://docs.docker.com/
- https://docs.docker.com/sandboxes/
- https://learn.microsoft.com/en-us/virtualization/windowscontainers/about/containers-vs-vm
- https://stackoverflow.com/questions/50974960/whats-the-difference-between-docker-and-python-virtualenv
- https://www.baeldung.com/cs/containers-vs-virtual-machines
- https://www.geeksforgeeks.org/devops/docker-or-virtual-machines-which-is-a-better-choice/
- https://www.geeksforgeeks.org/devops/how-is-docker-different-from-a-virtual-machine/

---

### Example Run 3: What is the Model Context Protocol (MCP) and how does it standardize tool calling for AI agents?

```text
Research question: What is the Model Context Protocol (MCP) and how does it standardize tool calling for AI agents?
[Step 1/6]
```

The **Model Context Protocol (MCP)** is an open-source standard introduced by Anthropic to streamline and standardize how artificial intelligence (AI) models and agents connect to external data sources, enterprise systems, and development tools [1, 2, 4].

Often described as a **"USB-C port for AI applications,"** MCP solves a major fragmentation problem in AI development [4]. Before MCP, every time an AI application or agent needed to integrate with a new tool (like GitHub, a specific SQL database, or Slack) or ingest data from a repository, developers had to write custom, tightly coupled integration code for each specific model and platform.

#### How MCP Architecture Works
MCP follows a client-server architecture built on top of standardized communication protocols (such as JSON-RPC) [5]:
1. **MCP Hosts / Clients:** The AI application (such as an AI-powered IDE or chat interface like Claude Desktop) acts as the host running an MCP client [5].
2. **MCP Servers:** Lightweight, standalone programs that expose specific data sources, tools, or prompt templates. For example, there are official MCP servers for local filesystems, Git repositories, databases, and web fetching [6].
3. **The Protocol Layer:** Establishes a common language between the client and servers, handling capability negotiation, security boundaries, and data transmission [5].

#### How MCP Standardizes Tool Calling for AI Agents
Tool calling allows an LLM to look at a user’s request, decide if it needs an external function or data source to answer, format a request to that tool, and process the output. MCP standardizes this entire lifecycle for agents in several key ways:

1. **Universal Schema for Tools (`tools/list` and `tools/call`)**
   Instead of every AI provider or framework defining its own proprietary JSON schema for tool definitions, MCP defines a standard protocol primitive for **Tools** [1, 7]:
   - **Discovery (`tools/list`):** When an agent spins up, the MCP client queries the connected MCP servers. The servers respond with a standardized list of available tools, complete with their descriptions, parameters, and expected input schemas.
   - **Execution (`tools/call`):** When the agent decides to invoke a tool, it sends a standardized tool-call request through the client to the server. The server executes the function and returns the results in a predictable, structured format that the agent can immediately ingest.
2. **Decoupling Agents from Integrations**
   With MCP, the burden of maintaining API integrations shifts from the AI application developer to the tool/data creator.
   - A database vendor or developer can write a single **MCP Server** for their database.
   - Any MCP-compatible AI agent or client can instantly use that database as a tool without requiring custom integration logic written specifically for that agent.
3. **Managing Context and Primitives Beyond Simple Tools**
   Tool calling is only part of what an agent needs. MCP standardizes a broader set of context primitives that work hand-in-hand with tool calling [7]:
   - **Resources:** Allow servers to expose data and file contents (e.g., pulling code files or logs directly into the agent’s context).
   - **Prompts:** Allow servers to pre-define reusable templates and workflows that guide how an agent interacts with specific tools.
   - **Sampling:** Allows the server to request completions from the client’s model when executing complex, multi-step agentic loops.
4. **Security and Capability Boundaries**
   Agents executing tools pose inherent security risks (e.g., unauthorized file deletion or database drops). MCP standardizes security control by implementing capability negotiations [5] and granular access controls (such as secure filesystem configurations [6]). Clients can explicitly grant or restrict what an MCP server can do, ensuring that tools run within defined sandboxes or require human-in-the-loop approval before executing high-impact actions.

#### Summary
By providing a universal language for tool discovery, execution parameters, and context sharing, MCP transforms AI agents from isolated chat interfaces into modular systems capable of safely plugging into any software environment.

> Note: No URLs were successfully fetched during this session.

**Search result URLs discovered (12):**
- https://en.wikipedia.org/wiki/Model_Context_Protocol
- https://github.com/modelcontextprotocol/servers
- https://modelcontextprotocol.info/docs/2026-07-28/learn/architecture/
- https://modelcontextprotocol.info/docs/concepts/architecture/
- https://modelcontextprotocol.info/specification/
- https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro
- https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture
- https://modelcontextprotocol.io/specification/2025-06-18
- https://modelcontextprotocol.io/specification/2025-06-18/architecture
- https://web.stanford.edu/class/cs329t/slides/Model+Context+Protocol+(+Yusuf+Ozuysal).pdf
- https://www.anthropic.com/engineering/code-execution-with-mcp
- https://www.anthropic.com/news/model-context-protocol
