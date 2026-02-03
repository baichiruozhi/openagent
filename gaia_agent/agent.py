"""GAIA-oriented general agent implementation."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

from gaia_agent.memory import ConversationMemory
from gaia_agent.planner import Planner
from gaia_agent.tools import BuiltinTools, ToolRegistry


@dataclass
class ModelConfig:
    model: str
    base_url: str
    api_key: str
    temperature: float = 0.2
    max_tokens: int = 1024


class OpenAIClient:
    def __init__(self, config: ModelConfig) -> None:
        self.config = config

    def chat(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "tools": tools,
        }
        response = requests.post(
            f"{self.config.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.config.api_key}"},
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        return response.json()


class GaiaAgent:
    def __init__(
        self,
        model_client: OpenAIClient,
        system_prompt: Optional[str] = None,
    ) -> None:
        self.model_client = model_client
        self.memory = ConversationMemory()
        self.tools = ToolRegistry()
        BuiltinTools(self.tools).install()
        self.planner = Planner()
        self.system_prompt = system_prompt or (
            "You are a generalist GAIA agent. Use tools when needed, "
            "cite sources, and keep answers concise."
        )
        self.memory.add("system", self.system_prompt)

    def ask(self, question: str) -> str:
        self.memory.add("user", question)
        plan = self.planner.build(question)
        tool_outputs: List[str] = []
        for step in plan[: self.planner.max_steps]:
            output = self.tools.run(step.tool, {"query": question, "url": question, "code": ""})
            tool_outputs.append(f"{step.tool}: {output}")
            self.memory.add("assistant", f"Tool {step.tool} output: {output}")

        response = self.model_client.chat(
            messages=self.memory.to_messages(),
            tools=self.tools.list_specs(),
        )
        answer = response["choices"][0]["message"]["content"]
        self.memory.add("assistant", answer)
        return "\n".join([answer] + tool_outputs)
