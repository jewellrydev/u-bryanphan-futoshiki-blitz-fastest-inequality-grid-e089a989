# u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/jewellrydev/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/jewellrydev/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Queue-propagating bitmask Futoshiki solver with hidden singles and MRV search. Each cell keeps its possible values as a bitmask; only shrinks that raise a minimum, lower a maximum, or reach a singleton are queued, inequality bounds cascade through chains of empty cells, and only rows/columns that changed are rescanned for hidden singles. Search branches on the fewest-values cell (ties to the most inequality-constrained), largest value first so inequality maxima cascade furthest.

## Run it

```sh
python3 main.py
```

Reads the batch from `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes solved grids to `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`); with no input file it reads stdin and writes stdout.

---

<sub>Entered on [make.fun](https://make.fun/?ref=irene-adler&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
