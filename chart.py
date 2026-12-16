"""Draw a self-contained SVG with the same axes for all three policies."""

from __future__ import annotations

from html import escape
from math import ceil
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from signals import Metrics


def draw(results: dict[str, tuple[Metrics, list[int]]], scenario: str, seed: int) -> str:
    length = len(next(iter(results.values()))[1])
    top = max(30, ceil(max(m.peak_queue for m, _ in results.values()) / 30) * 30)
    colors = ("#ff9865", "#94a7ff", "#45e2bd")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 460" width="1000" height="460">',
        '<title>Vehicles waiting over time, grouped by signal policy</title>',
        '<rect width="1000" height="460" rx="18" fill="#101c2b"/>',
        '<g font-family="Arial, sans-serif" fill="#f6fafc">',
        '<text x="38" y="52" font-weight="bold" font-size="28">Vehicles waiting</text>',
        f'<text x="956" y="50" font-size="18" text-anchor="end">{escape(scenario.title())}  /  Seed {seed}</text>',
    ]
    for n in range(4):
        y = 288 - 66 * n
        parts.extend([
            f'<path d="M78 {y}H956" stroke="#324457"/>',
            f'<text x="62" y="{y+6}" text-anchor="end" font-size="17" fill="#abc1d4">{top*n//3}</text>',
            f'<text x="{78+n*288}" y="320" text-anchor="middle" font-size="16" fill="#abc1d4">{length*n/180:.1f} min</text>',
        ])
    for i, (name, (metrics, history)) in enumerate(results.items()):
        color = colors[i]
        x = 50 + i * 312
        # Sample every 30 seconds and always include the end of the run.
        times = (*range(0, length, 30), length)
        points = " ".join(f"{78+878*t/length:.1f},{288-198*(history[t-1] if t else 0)/top:.1f}"
                          for t in times)
        parts.extend([
            f'<polyline points="{points}" stroke="{color}" stroke-width="2.6" fill="none" stroke-linejoin="round"/>',
            f'<rect x="{x}" y="362" width="24" height="6" rx="3" fill="{color}"/>',
            f'<text x="{x+35}" y="372" font-size="20" font-weight="bold" fill="{color}">{escape(name)}</text>',
            f'<text x="{x}" y="413" font-size="22">{metrics.still_waiting:,} left in queue</text>',
        ])
    return "\n".join(parts + ["</g></svg>"])
