# LangGraph Multi-Agent System with Human-in-the-Loop

## Project Overview

This project implements a supervisor-based multi-agent workflow using LangGraph. It coordinates multiple specialized agents to process user queries and demonstrates intelligent task routing, custom state management, persistent workflow checkpointing, and human approval for critical operations.

A supervisor node analyzes incoming queries and routes them to the appropriate specialized agent. The workflow uses SQLite checkpointing to preserve execution states and supports resuming interrupted workflows, even after application restarts.

## Objectives

- Develop a supervisor-based multi-agent architecture using LangGraph.
- Implement multiple specialized agents for different tasks.
- Design a custom state schema for managing workflow information.
- Implement persistent checkpointing using SQLite.
- Support workflow interruption and resumption.
- Integrate human approval before executing critical operations.
- Demonstrate reliable workflow coordination and state management.

## System Architecture

The system consists of the following components:

1. **Supervisor:** Analyzes user queries and routes them to the appropriate agent.
2. **Research Agent:** Processes informational queries and organizes research topics.
3. **Math Agent:** Handles mathematical queries and calculations.
4. **Critical Operation Tool:** Simulates sensitive operations that require human approval.
5. **Custom State Schema:** Maintains query information, agent responses, execution history, and approval status.
6. **SQLite Checkpointer:** Saves workflow checkpoints and enables interrupted workflows to resume.

## Technologies Used

- Python
- LangGraph
- LangChain
- SQLite
- TypedDict
- VS Code
- Git and GitHub

## Project Structure

```text
LangGraph-Multi-Agent-System/
│
├── agents/
│   ├── __init__.py
│   ├── math_agent.py
│   └── research_agent.py
│
├── tools/
│   ├── __init__.py
│   └── critical_tool.py
│
├── database/
│
├── graph.py
├── main.py
├── state.py
├── requirements.txt
└── .gitignore
```

## Key Features

### 1. Supervisor-Based Routing

The supervisor analyzes incoming queries and routes them to the Math Agent, Research Agent, or Critical Operation workflow.

### 2. Custom State Management

A custom `AgentState` schema manages user queries, routing decisions, responses, execution history, and human approval information.

### 3. SQLite Persistent Checkpointing

The system uses LangGraph's SQLite checkpointer to save workflow states and maintain execution continuity.

### 4. Human-in-the-Loop Approval

The critical operation workflow uses LangGraph's `interrupt()` mechanism to pause execution and request human authorization.

- Approval: The simulated critical operation executes.
- Rejection: The operation is cancelled.

### 5. Workflow Resume

Using a persistent thread ID and SQLite checkpointing, an interrupted workflow can be resumed after restarting the application through LangGraph's `Command(resume=...)`.

## Installation and Setup

### Prerequisites

- Python 3.13 or compatible version
- Git
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/zainab-azhar142/LangGraph-Multi-Agent-System.git
cd LangGraph-Multi-Agent-System
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Application

```bash
python main.py
```

## Testing and Demonstration

The following scenarios have been tested locally:

| Test Scenario | Result |
|---|---|
| Mathematical query routing | Passed |
| Research query routing | Passed |
| Critical operation approval | Passed |
| Critical operation rejection | Passed |
| SQLite checkpoint creation | Passed |
| Workflow resume after application restart | Passed |
| Rejection after application restart | Passed |

### Example Queries

**Math Agent**

```text
What is 50 + 70?
```

Expected result: `120`

**Research Agent**

```text
Explain Machine Learning
```

**Critical Operation**

```text
Publish the generated report
```

The system requests human approval before executing the simulated operation.

## Future Enhancements

- Integrate an LLM-powered supervisor for more flexible routing.
- Enhance research capabilities using external information sources.
- Implement more specialized agents and tools.
- Add improved error handling and execution monitoring.
- Support unique conversation threads and multiple users.
- Develop a user-friendly interface.

## Author

**Zainab Azhar**

GitHub: [zainab-azhar142](https://github.com/zainab-azhar142)

## License

This project is developed for academic and educational purposes.