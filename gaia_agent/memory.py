"""Memory primitives for the GAIA agent."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class MemoryEntry:
    role: str
    content: str


@dataclass
class ConversationMemory:
    entries: List[MemoryEntry] = field(default_factory=list)

    def add(self, role: str, content: str) -> None:
        self.entries.append(MemoryEntry(role=role, content=content))

    def to_messages(self) -> List[dict]:
        return [{"role": entry.role, "content": entry.content} for entry in self.entries]
