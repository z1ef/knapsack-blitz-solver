# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/z1ef/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/z1ef/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in a single Python file (standard library only), built for speed: it reads a batch of knapsack instances from stdin and prints the exact optimal value for each. Per case it picks the cheapest exact method for the shape — meet-in-the-middle for small N with huge capacity, dense DP by weight or by value (whichever table is smaller) with a tight list-comprehension inner loop, or a sparse Pareto-frontier DP when both tables would be huge. Zero-weight, non-positive and overweight items are filtered first; every answer is the exact optimum, never an approximation.

## Run it

```sh
python3 main.py < cases.txt
```

Input format: first line T (number of cases), then per case a line `N W` followed by N lines `weight value`. Output: one line per case, the maximum total value within capacity W.

## Example

```sh
printf '2\n3 5\n1 2\n2 3\n3 4\n2 10\n5 10\n4 40\n' | python3 main.py
# 7
# 50
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=3p1xdg1h&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
