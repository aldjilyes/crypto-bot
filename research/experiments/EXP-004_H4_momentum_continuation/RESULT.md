# Result — dev year 2023: FAILED AT DEV (not run on 2024/2025, per spec)
All pre-registered configurations have a negative mean net return per trade in 2023 (`results/2023.json`, `results/trades_2023.csv.gz`).

Gross vs net per configuration (% per trade):

| cfg                    |   n |   gross |    net |   cost |
|:-----------------------|----:|--------:|-------:|-------:|
| {"M4": 0.2, "E": "E3"} | 662 |  -0.4   | -0.75  |  0.351 |
| {"M4": 0.2, "E": "E4"} | 662 |  -0.239 | -0.609 |  0.37  |
| {"M4": 0.4, "E": "E3"} | 167 |   0.24  | -0.073 |  0.313 |
| {"M4": 0.4, "E": "E4"} | 167 |  -0.143 | -0.471 |  0.328 |

**Status: REJECTED** (criterion C.1). The 7 USDT and 37 USDT account results are in `results/2023.json`.
