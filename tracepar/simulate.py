"""Simulate sequential and parallel execution of agent traces."""

from __future__ import annotations

from dataclasses import dataclass

from .trace import Trace
from .schedule import Schedule


@dataclass
class SimEvent:
    """A single step execution event in a simulation timeline."""

    step_id: str
    action: str
    start_ms: float
    end_ms: float
    wave: int

    @property
    def duration_ms(self) -> float:
        return self.end_ms - self.start_ms


def simulate_sequential(trace: Trace) -> tuple[list[SimEvent], float]:
    """Simulate sequential (original) execution order.

    Returns (events, total_time_ms).
    """
    events: list[SimEvent] = []
    clock = 0.0

    for i, step in enumerate(trace.steps):
        events.append(
            SimEvent(
                step_id=step.id,
                action=step.action,
                start_ms=clock,
                end_ms=clock + step.duration_ms,
                wave=i,
            )
        )
        clock += step.duration_ms

    return events, clock


def simulate_parallel(
    trace: Trace,
    schedule: Schedule,
    max_workers: int | None = None,
) -> tuple[list[SimEvent], float]:
    """Simulate parallel execution following the computed schedule.

    If max_workers is set, waves wider than that limit are split into
    sub-waves that each fit within the worker budget.

    Returns (events, total_time_ms).
    """
    step_map = {s.id: s for s in trace.steps}
    events: list[SimEvent] = []
    clock = 0.0

    for wave_idx, wave in enumerate(schedule.waves):
        if max_workers and len(wave) > max_workers:
            # Split oversized wave into sub-waves
            sub_waves = [
                wave[i : i + max_workers] for i in range(0, len(wave), max_workers)
            ]
        else:
            sub_waves = [wave]

        for sub_wave in sub_waves:
            sub_duration = max(step_map[sid].duration_ms for sid in sub_wave)
            for sid in sub_wave:
                step = step_map[sid]
                events.append(
                    SimEvent(
                        step_id=sid,
                        action=step.action,
                        start_ms=clock,
                        end_ms=clock + step.duration_ms,
                        wave=wave_idx,
                    )
                )
            clock += sub_duration

    return events, clock
