# Result — dev year 2023: FAILED AT DEV (not run on 2024/2025, per spec)
All pre-registered configurations have a negative mean net return per trade in 2023 (`results/2023.json`, `results/trades_2023.csv.gz`).

Gross vs net per configuration (% per trade):

| cfg                    |    n |   gross |    net |   cost |
|:-----------------------|-----:|--------:|-------:|-------:|
| {"Q": 0.1, "E": "E3"}  |  990 |  -0.875 | -1.386 |  0.511 |
| {"Q": 0.1, "E": "E4"}  |  990 |  -0.747 | -1.291 |  0.544 |
| {"Q": 0.25, "E": "E3"} | 1958 |  -0.509 | -1.017 |  0.507 |
| {"Q": 0.25, "E": "E4"} | 1958 |  -0.558 | -1.1   |  0.542 |

**Status: REJECTED** (criterion C.1). The 7 USDT and 37 USDT account results are in `results/2023.json`.
