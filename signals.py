"""Replay three green-time policies against one deterministic stream of arrivals."""

from __future__ import annotations

from argparse import ArgumentParser
from dataclasses import asdict, dataclass
from functools import partial
import json
from pathlib import Path
from random import Random
from typing import Callable, NamedTuple


class Demand(NamedTuple):
    east_west: int
    north_south: int


Policy = Callable[[Demand], int]
GREEN = 120  # seconds shared by the two directions
CLEARANCE = 5  # seconds of all-red after each green
CYCLE = GREEN + 2 * CLEARANCE


def fixed(_: Demand, split: int = 90) -> int:
    return split


def adaptive(queue: Demand) -> int:
    """Choose the east-west share using only the queues at the cycle boundary."""
    if not sum(queue):
        return GREEN // 2
    share = round(GREEN * queue.east_west / sum(queue))
    return min(90, max(30, share))


def arrivals(seed: int, cycles: int, scenario: str) -> list[Demand]:
    """Generate independent Bernoulli arrivals per second for each approach."""
    rates = {"balanced": (0.34, 0.34), "commute": (0.56, 0.18)}
    rng = Random(seed)
    trace = []
    for cycle in range(cycles):
        if scenario == "surge":
            # A cross-street rush interrupts the usual east-west commute.
            cross_street = cycles <= 3 * cycle < 2 * cycles
            east, north = (0.18, 0.56) if cross_street else rates["commute"]
        else:
            east, north = rates[scenario]
        for _ in range(CYCLE):
            trace.append(Demand(int(rng.random() < east), int(rng.random() < north)))
    return trace


@dataclass(frozen=True)
class Metrics:
    arrivals: int
    departures: int
    still_waiting: int
    peak_queue: int
    vehicle_seconds: int


def replay(trace: list[Demand], policy: Policy) -> tuple[Metrics, list[int]]:
    """Arrivals enter before service. Count vehicles still waiting after service."""
    east = north = entered = served = 0
    history = []
    for t, incoming in enumerate(trace):
        phase = t % CYCLE
        if phase == 0:
            split = policy(Demand(east, north))
            if not isinstance(split, int) or not 30 <= split <= 90:
                raise ValueError("Each direction needs 30 to 90 seconds of green")
        east += incoming.east_west
        north += incoming.north_south
        entered += sum(incoming)
        if phase < split and east:
            east -= 1
            served += 1
        elif split + CLEARANCE <= phase < CYCLE - CLEARANCE and north:
            north -= 1
            served += 1
        history.append(east + north)
    metrics = Metrics(entered, served, east + north, max(history, default=0), sum(history))
    return metrics, history


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--cycles", type=int, choices=range(3, 121), metavar="3..120", default=18)
    parser.add_argument("--scenario", choices=["surge", "balanced", "commute"], default="surge")
    parser.add_argument("--svg", type=Path, help="Write a chart to this path")
    args = parser.parse_args()
    trace = arrivals(args.seed, args.cycles, args.scenario)
    policies = {"90/30": fixed, "60/60": partial(fixed, split=60), "Adaptive": adaptive}
    results = {name: replay(trace, policy) for name, policy in policies.items()}
    print(json.dumps({name: asdict(result[0]) for name, result in results.items()}, indent=2))
    if args.svg:
        from chart import draw

        args.svg.write_text(draw(results, args.scenario, args.seed), encoding="utf-8")


if __name__ == "__main__":
    main()
