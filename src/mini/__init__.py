import asyncio
import itertools
import time
from collections import defaultdict


class Memory:
    def __init__(self):
        self.store = defaultdict(list)

    def write(self, key, value):
        self.store[key].append(value)

    def read(self, key):
        return list(self.store.get(key, []))

    def last(self, key, default=None):
        v = self.store.get(key)
        return v[-1] if v else default


class Agent:
    def __init__(self, name, handler=None, retries=0, backoff=0.1):
        self.name = name
        self.handler = handler
        self.retries = retries
        self.backoff = backoff
        self.successors = []

    def __rshift__(self, other):
        if not isinstance(other, Agent):
            raise TypeError("Agent >> Agent only")
        self.successors.append(other)
        return other

    def run(self, payload, memory):
        result = payload
        if self.handler:
            error = None
            for i in range(self.retries + 1):
                try:
                    result = self.handler(payload, memory)
                    break
                except Exception as e:
                    error = e
                    time.sleep(self.backoff * 2**i)
            else:
                raise error
        for nxt in self.successors:
            nxt.run(result, memory)
        return result


class BatchAgent(Agent):
    def run(self, payload, memory):
        for item in payload:
            for nxt in self.successors:
                nxt.run(item, memory)
        return payload


class SwitchAgent(Agent):
    def __init__(self, true_branch, false_branch):
        super().__init__("Switch")
        self.true_branch = true_branch
        self.false_branch = false_branch

    def run(self, payload, memory):
        branch = self.true_branch if bool(payload) else self.false_branch
        branch.run(payload, memory)
        return payload


class AgentFlow:
    def __init__(self):
        self.agents = []
        self.memory = Memory()

    def add(self, *agents):
        self.agents.extend(agents)
        return self

    def run(self, payload):
        all_agents = set(self.agents)
        downstream = set(
            itertools.chain.from_iterable(a.successors for a in self.agents)
        )
        roots = [a for a in all_agents if a not in downstream]
        for root in roots:
            root.run(payload, self.memory)
        return self.memory


class AsyncAgent:
    def __init__(self, name, handler=None, retries=0, backoff=0.1):
        self.name = name
        self.handler = handler
        self.retries = retries
        self.backoff = backoff
        self.successors = []

    def __rshift__(self, other):
        if not isinstance(other, AsyncAgent):
            raise TypeError("AsyncAgent >> AsyncAgent only")
        self.successors.append(other)
        return other

    async def run(self, payload, memory):
        result = payload
        if self.handler:
            error = None
            for i in range(self.retries + 1):
                try:
                    result = await self.handler(payload, memory)
                    break
                except Exception as e:
                    error = e
                    await asyncio.sleep(self.backoff * 2**i)
            else:
                raise error
        for nxt in self.successors:
            await nxt.run(result, memory)
        return result


class AsyncBatchAgent(AsyncAgent):
    async def run(self, payload, memory):
        for item in payload:
            for nxt in self.successors:
                await nxt.run(item, memory)
        return payload


class AsyncSwitchAgent(AsyncAgent):
    def __init__(self, true_branch, false_branch):
        super().__init__("SwitchAsync")
        self.true_branch = true_branch
        self.false_branch = false_branch

    async def run(self, payload, memory):
        branch = self.true_branch if bool(payload) else self.false_branch
        await branch.run(payload, memory)
        return payload


class AsyncAgentFlow:
    def __init__(self):
        self.agents = []
        self.memory = Memory()

    def add(self, *agents):
        self.agents.extend(agents)
        return self

    async def run(self, payload):
        all_agents = set(self.agents)
        downstream = set(
            itertools.chain.from_iterable(a.successors for a in self.agents)
        )
        roots = [a for a in all_agents if a not in downstream]
        for root in roots:
            await root.run(payload, self.memory)
        return self.memory
