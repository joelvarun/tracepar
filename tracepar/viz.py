"""Visualization: before/after charts and Gantt timelines."""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

from .simulate import SimEvent
from .trace import Trace


def plot_before_after(results: list[dict], output_path: str) -> None:
    """Generate a grouped bar chart comparing sequential vs parallel latency.

    Each entry in results should have keys:
      name, sequential_ms, parallel_ms, speedup
    """
    names = [r["name"] for r in results]
    seq = [r["sequential_ms"] for r in results]
    par = [r["parallel_ms"] for r in results]
    spd = [r["speedup"] for r in results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

    x = np.arange(len(names))
    w = 0.32

    b1 = ax1.bar(x - w / 2, seq, w, label="Sequential (baseline)", color="#c0392b")
    b2 = ax1.bar(x + w / 2, par, w, label="Parallel (tracepar)", color="#27ae60")

    ax1.set_ylabel("Total Latency (ms)")
    ax1.set_title("Agent Task Latency: Sequential vs Parallel")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=18, ha="right", fontsize=9)
    ax1.legend(loc="upper left")
    ax1.grid(axis="y", alpha=0.25)

    for bar_group in (b1, b2):
        for bar in bar_group:
            h = bar.get_height()
            ax1.annotate(
                f"{h:.0f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    b3 = ax2.bar(x, spd, w * 1.8, color="#2980b9")
    ax2.set_ylabel("Speedup Factor (x)")
    ax2.set_title("Parallelization Speedup")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=18, ha="right", fontsize=9)
    ax2.axhline(y=1.0, color="gray", linestyle="--", alpha=0.5, label="1x (no gain)")
    ax2.legend(loc="upper left")
    ax2.grid(axis="y", alpha=0.25)

    for bar in b3:
        h = bar.get_height()
        ax2.annotate(
            f"{h:.2f}x",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Chart saved to {output_path}")


def plot_gantt(
    trace: Trace,
    seq_events: list[SimEvent],
    par_events: list[SimEvent],
    seq_total: float,
    par_total: float,
    output_path: str,
) -> None:
    """Generate a side-by-side Gantt chart: sequential vs parallel."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(16, max(6, len(trace.steps) * 0.55)))

    cmap = plt.cm.Set3(np.linspace(0, 1, len(trace.steps)))
    id_to_color = {s.id: cmap[i] for i, s in enumerate(trace.steps)}

    # Sequential
    for i, ev in enumerate(seq_events):
        ax1.barh(
            i,
            ev.duration_ms,
            left=ev.start_ms,
            color=id_to_color[ev.step_id],
            edgecolor="black",
            linewidth=0.5,
        )
        ax1.text(
            ev.start_ms + ev.duration_ms / 2,
            i,
            ev.action,
            ha="center",
            va="center",
            fontsize=7,
        )
    ax1.set_yticks(range(len(seq_events)))
    ax1.set_yticklabels([e.step_id for e in seq_events], fontsize=7)
    ax1.set_xlabel("Time (ms)")
    ax1.set_title(f"Sequential Execution: {seq_total:.0f} ms")
    ax1.invert_yaxis()

    # Parallel
    for i, ev in enumerate(par_events):
        ax2.barh(
            i,
            ev.duration_ms,
            left=ev.start_ms,
            color=id_to_color[ev.step_id],
            edgecolor="black",
            linewidth=0.5,
        )
        ax2.text(
            ev.start_ms + ev.duration_ms / 2,
            i,
            ev.action,
            ha="center",
            va="center",
            fontsize=7,
        )
    ax2.set_yticks(range(len(par_events)))
    ax2.set_yticklabels([e.step_id for e in par_events], fontsize=7)
    ax2.set_xlabel("Time (ms)")
    ax2.set_title(f"Parallel Execution (tracepar): {par_total:.0f} ms")
    ax2.invert_yaxis()

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  Gantt chart saved to {output_path}")
