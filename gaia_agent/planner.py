"""Planning utilities for the GAIA agent."""

from dataclasses import dataclass
from typing import List


@dataclass
class PlanStep:
    description: str
    tool: str


class Planner:
    def __init__(self, max_steps: int = 6) -> None:
        self.max_steps = max_steps

    def build(self, question: str) -> List[PlanStep]:
        if "http" in question or "www" in question:
            return [PlanStep(description="Inspect the provided URL.", tool="browse_url")]
        if "calculate" in question or "compute" in question:
            return [PlanStep(description="Run a Python calculation.", tool="python")]
        return [PlanStep(description="Search for supporting evidence.", tool="web_search")]
