"""Dependency analysis for agent execution traces.

Discovers data flow dependencies between steps by scanning input values
for references to earlier steps' outputs. Reference patterns supported:

  - "$step_id.outputs.field"
  - "$step_id.outputs.field[0]"
  - Nested references inside lists and dicts
  - Any string containing a known step ID as a substring
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from .trace import Trace


@dataclass
class Dependency:
    """A dependency edge between two steps."""

    source: str  # step that produces
    target: str  # step that consumes
    fields: list[str]  # which input fields create the dependency
    dep_type: str  # "data_flow" or "state"

    def __repr__(self) -> str:
        return f"Dep({self.source} -> {self.target}, {self.dep_type}, fields={self.fields})"


def _find_references(value: Any, step_ids: set[str]) -> set[str]:
    """Recursively find references to other steps inside a value."""
    refs: set[str] = set()
    if isinstance(value, str):
        for sid in step_ids:
            if sid in value:
                refs.add(sid)
    elif isinstance(value, dict):
        for v in value.values():
            refs.update(_find_references(v, step_ids))
    elif isinstance(value, (list, tuple)):
        for v in value:
            refs.update(_find_references(v, step_ids))
    return refs


def analyze_dependencies(trace: Trace) -> list[Dependency]:
    """Extract all dependencies from a trace via data flow analysis.

    Scans each step's inputs for references to other steps' IDs.
    Only backward references (earlier step -> later step) are recorded.

    Returns a list of Dependency objects.
    """
    step_ids = trace.step_ids
    step_order = {s.id: i for i, s in enumerate(trace.steps)}
    deps: list[Dependency] = []

    for step in trace.steps:
        # Collect all references grouped by input field
        field_refs: dict[str, set[str]] = {}
        for field_name, field_value in step.inputs.items():
            refs = _find_references(field_value, step_ids)
            for ref in refs:
                if ref != step.id and step_order[ref] < step_order[step.id]:
                    field_refs.setdefault(ref, set()).add(field_name)

        # Create one dependency per source step
        for source_id, fields in field_refs.items():
            deps.append(
                Dependency(
                    source=source_id,
                    target=step.id,
                    fields=sorted(fields),
                    dep_type="data_flow",
                )
            )

    return deps


def build_adjacency(
    trace: Trace, deps: list[Dependency]
) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Build forward and reverse adjacency lists from dependencies.

    Returns (forward_adj, reverse_adj) where:
      forward_adj[a] = {b, c, ...}  means a -> b, a -> c (a is depended on by b, c)
      reverse_adj[b] = {a, ...}     means b depends on a
    """
    forward: dict[str, set[str]] = {s.id: set() for s in trace.steps}
    reverse: dict[str, set[str]] = {s.id: set() for s in trace.steps}

    for d in deps:
        forward[d.source].add(d.target)
        reverse[d.target].add(d.source)

    return forward, reverse
