"""Compare mean cumulative delays on 100 paired arrival streams per scenario."""

from functools import partial
from statistics import mean

from signals import adaptive, arrivals, fixed, replay


def main() -> None:
    print("Scenario      90/30     60/60  Adaptive  (vehicle-seconds)")
    for scenario in ("commute", "balanced", "surge"):
        totals = []
        for seed in range(100):
            trace = arrivals(seed, 18, scenario)
            policies = fixed, partial(fixed, split=60), adaptive
            totals.append([replay(trace, policy)[0].vehicle_seconds for policy in policies])
        averages = (mean(column) for column in zip(*totals))
        print(f"{scenario:10}" + "".join(f"{value:9,.0f}" for value in averages))


if __name__ == "__main__":
    main()
