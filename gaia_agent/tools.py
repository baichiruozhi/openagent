"""Tooling interfaces for the GAIA agent."""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable[[Dict[str, Any]], str]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, ToolSpec] = {}

    def register(self, tool: ToolSpec) -> None:
        self._tools[tool.name] = tool

    def list_specs(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            }
            for tool in self._tools.values()
        ]

    def run(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> str:
        if name not in self._tools:
            raise ValueError(f"Unknown tool: {name}")
        return self._tools[name].handler(arguments or {})


class BuiltinTools:
    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def install(self) -> None:
        self.registry.register(
            ToolSpec(
                name="scratchpad",
                description="Write intermediate reasoning or working notes.",
                parameters={"type": "object", "properties": {"text": {"type": "string"}}},
                handler=lambda args: args.get("text", ""),
            )
        )
        self.registry.register(
            ToolSpec(
                name="web_search",
                description="Search the web for up-to-date information.",
                parameters={
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                },
                handler=lambda args: f"[search stub] query={args.get('query')}" ,
            )
        )
        self.registry.register(
            ToolSpec(
                name="browse_url",
                description="Fetch and summarize a URL.",
                parameters={
                    "type": "object",
                    "properties": {"url": {"type": "string"}},
                    "required": ["url"],
                },
                handler=lambda args: f"[browse stub] url={args.get('url')}" ,
            )
        )
        self.registry.register(
            ToolSpec(
                name="python",
                description="Execute lightweight Python calculations.",
                parameters={
                    "type": "object",
                    "properties": {"code": {"type": "string"}},
                    "required": ["code"],
                },
                handler=self._python_handler,
            )
        )

    def _python_handler(self, args: Dict[str, Any]) -> str:
        code = args.get("code", "")
        local_vars: Dict[str, Any] = {}
        exec(code, {}, local_vars)
        return str(local_vars.get("result", ""))
