# Result — dev year 2023: FAILED AT DEV (not run on 2024/2025, per spec)
All pre-registered configurations have a negative mean net return per trade in 2023 (`results/2023.json`, `results/trades_2023.csv.gz`).

Gross vs net per configuration (% per trade):

| cfg                     |    n |   gross |    net |   cost |
|:------------------------|-----:|--------:|-------:|-------:|
| {"P": 0.005, "E": "E3"} | 8456 |   0.417 | -0.038 |  0.454 |
| {"P": 0.005, "E": "E4"} | 8456 |   0.201 | -0.284 |  0.485 |
| {"P": 0.015, "E": "E3"} | 8595 |   0.36  | -0.099 |  0.459 |
| {"P": 0.015, "E": "E4"} | 8595 |   0.115 | -0.375 |  0.49  |

**Status: REJECTED** (criterion C.1). The 7 USDT and 37 USDT account results are in `results/2023.json`.
