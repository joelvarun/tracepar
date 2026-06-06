"""tracepar: Dependency-aware parallel scheduling for LLM agent traces."""

__version__ = "0.1.0"

from .trace import Step, Trace
from .deps import Dependency, analyze_dependencies
from .schedule import Schedule, create_schedule
from .simulate import SimEvent, simulate_parallel, simulate_sequential

__all__ = [
    "Step",
    "Trace",
    "Dependency",
    "analyze_dependencies",
    "Schedule",
    "create_schedule",
    "SimEvent",
    "simulate_parallel",
    "simulate_sequential",
]
