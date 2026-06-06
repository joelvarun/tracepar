"""Trace data structures and parsing."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Step:
    """A single step in an agent execution trace."""

    id: str
    action: str
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    duration_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Step({self.id!r}, action={self.action!r}, duration={self.duration_ms}ms)"


@dataclass
class Trace:
    """A complete agent execution trace (ordered sequence of steps)."""

    name: str
    steps: list[Step]

    @property
    def total_sequential_time(self) -> float:
        """Total time if all steps run sequentially."""
        return sum(s.duration_ms for s in self.steps)

    @property
    def step_ids(self) -> set[str]:
        return {s.id for s in self.steps}

    def get_step(self, step_id: str) -> Step:
        for s in self.steps:
            if s.id == step_id:
                return s
        raise KeyError(f"No step with id {step_id!r}")

    @classmethod
    def from_dict(cls, data: dict) -> Trace:
        steps = []
        for s in data["steps"]:
            steps.append(
                Step(
                    id=s["id"],
                    action=s["action"],
                    inputs=s.get("inputs", {}),
                    outputs=s.get("outputs", {}),
                    duration_ms=s["duration_ms"],
                    metadata=s.get("metadata", {}),
                )
            )
        return cls(name=data["name"], steps=steps)

    @classmethod
    def from_json(cls, path: str) -> Trace:
        with open(path) as f:
            return cls.from_dict(json.load(f))

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "steps": [
                {
                    "id": s.id,
                    "action": s.action,
                    "inputs": s.inputs,
                    "outputs": s.outputs,
                    "duration_ms": s.duration_ms,
                    "metadata": s.metadata,
                }
                for s in self.steps
            ],
        }

    def __repr__(self) -> str:
        return f"Trace({self.name!r}, {len(self.steps)} steps, {self.total_sequential_time:.0f}ms)"
