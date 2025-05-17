# Mini Agents Framework

A minimalist, lightweight mini agents ai framework for building complex AI workflows with both synchronous and asynchronous execution. It provides core primitives (Agents, Memory, Flows) and optional extensions for popular patterns (ReAct, CodeAct, Tool Agent, Reflection, Multi-Agent Workflows, Agentic RAG) using OpenAI as the LLM.

## Features

* **Core**:

  * `Agent` & `AsyncAgent` primitives for sync/async nodes
  * `AgentFlow` & `AsyncAgentFlow` for pipeline execution
  * `BatchAgent`, `SwitchAgent` variants for splitting and conditional branching
  * Built‑in retries and backoff
  * `Memory` store for shared state
* **Extras** (`[extensions]`):

  * ReAct Agent pattern (Reasoning + Acting)
  * CodeAct Agent (code generation & execution)
  * Tool Agent (LLM selects and invokes tools)
  * Reflection Agent (self‑critique loops)
  * Multi‑Agent Workflows
  * Agentic RAG (retrieval‑augmented generation)

## Installation

### Core only

```bash
pip install mini
```

### Core + Extensions

```bash
pip install mini[extensions]
```

## Quickstart

### Sync Usage

```python
from mini import Agent, BatchAgent, SwitchAgent, AgentFlow, Memory

# Define agents
a1 = Agent("Double", lambda x, mem: mem.write("result", x*2) or x*2)
a2 = Agent("AddThree", lambda x, mem: mem.write("result", x+3))

# Wire and run
flow = (AgentFlow()
        .add(a1, a2))
a1 >> a2
mem = flow.run(5)
print(mem.read("result"))  # [10, 8]
```

### Async Usage

```python
import asyncio
from mini import AsyncAgent, AsyncBatchAgent, AsyncSwitchAgent, AsyncAgentFlow

async def main():
    a1 = AsyncAgent("Triple", lambda x, mem: mem.write("out", x*3) or x*3)
    a2 = AsyncAgent("MinusOne", lambda x, mem: mem.write("out", x-1))
    a1 >> a2
    mem = await (AsyncAgentFlow().add(a1, a2).run(7))
    print(mem.read("out"))  # [21, 6]

asyncio.run(main())
```

## Using Patterns (Extensions)

```python
from mini.extensions.react import build_react_agent

agent = build_react_agent()
mem = agent.run("How to sort a list efficiently?")
print(mem.read("action"))
```

Available patterns:

* `extensions.react.build_react_agent()`
* `extensions.codeact.build_codeact_agent()`
* `extensions.toolagent.build_tool_agent()`
* `extensions.reflection.build_reflection_agent()`
* `extensions.multi_agent.build_multi_agent_workflow()`
* \`extensions.rag.build\_rag\_agent(retriever: Callable)

## Contributing

1. Fork the repo
2. Create a branch: `git checkout -b feature/...`
3. Commit your changes
4. Open a PR

## License

MIT
