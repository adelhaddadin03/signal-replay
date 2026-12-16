# Signal Replay

**When does adapting a traffic signal actually help?** Run three controllers against identical arrivals. A rush on the cross street rewards adaptation. With steady demand, a simple fixed split can win.

![Waiting vehicles over 39 simulated minutes. At the end of this surge, 238 remain with 90/30 timing, 115 with 60/60 and 27 with adaptive timing.](queues.svg)

## Try it in a minute

Python 3.10+ with only the standard library. Run these commands from the repository root.

```sh
python signals.py --scenario surge --seed 42 --svg queues.svg
python signals.py --scenario commute
python signals.py --scenario balanced
python benchmark.py
python -m unittest -v
```

The first command prints JSON and regenerates the chart. Change `--seed` or choose `--cycles` from 3 to 120 to try another experiment. The benchmark covers 100 seeds per scenario.

## What changes the result?

The table shows mean cumulative delay in vehicle-seconds over 18 cycles. **Lower is better.** Each row uses seeds 0 through 99. The chart above shows just one of those runs.

| Demand pattern | Fixed 90/30 | Fixed 60/60 | Adaptive |
| --- | ---: | ---: | ---: |
| Steady east-west commute | **37,968** | 301,902 | 39,930 |
| Balanced | 327,998 | **45,150** | 62,242 |
| Cross-street surge | 320,958 | 151,292 | **67,037** |

The adaptive rule reacts to queues left over from the previous cycle. It can waste green time chasing random fluctuations in steady traffic. During the surge, the extra demand persists long enough for that feedback to help.

## How the comparison works

- **Same inputs.** [signals.py](signals.py) generates the entire arrival trace once per seed. Each policy receives the same traffic. Only current queue lengths are available when it picks the next split.
- **Same capacity.** Each cycle has 120 seconds of green and two five-second clearance periods. One vehicle can leave per green second. The adaptive rule divides green time in proportion to the backlog, with a 30-second minimum per direction.
- **Same accounting.** Each second, arrivals join the queues, one eligible vehicle can depart, and every remaining vehicle adds one vehicle-second to cumulative delay. The JSON includes unfinished trips so a controller cannot hide congestion by serving fewer cars.
- **Checks.** [Tests](test_signals.py) cover reproducibility, vehicle conservation, clearance intervals, minimum green time, observation timing and delay at the end of a run.

The commute scenario uses per-second arrival probabilities of 0.56 east-west and 0.18 north-south. The surge swaps them for the middle third of the run. Balanced traffic uses 0.34 in both directions. This deliberately simple model omits lane changes, turning movements and spillback. Use it for experiments only.

## Where this came from

For our Data Science and AI capstone at Princess Sumaya University for Technology, I wrote the traffic control software in Python. Our team included Hanan Hirzallah, Azd Alhasan and me, Adel Alhaddadin, supervised by Prof. Mohammad Azzeh.

The [original implementation](https://github.com/adelhaddadin/TrafficLightManagementSystem) uses SUMO and TraCI, a PyTorch deep Q-network and prioritized experience replay. I also built FastAPI endpoints for vehicle counts, occupancy and emissions. Our report compared the learned controller with a 90/30 schedule over 4,500 simulated seconds of heavy traffic. It estimated 58.64% lower CO₂ emissions in that scenario. That estimate belongs to the simulation and does not establish a real-world reduction.

Signal Replay is a separate, AI-assisted companion experiment. It isolates the timing decision so anyone can run it without SUMO, a trained model or a GPU. It uses a queue-based rule and measures delay only. The original emissions result comes from section 7.2.1 of the capstone report.
