"""Cross-check: run freqtrade's OWN Backtesting engine offline (exchange markets patched, no network)
on a few pairs and compare trades with run.py's simulator. Usage: python ft_backtest_offline.py STRAT PAIR1,PAIR2 TIMERANGE"""
import sys, json, logging
from pathlib import Path
from unittest.mock import patch, MagicMock, PropertyMock
import pandas as pd
logging.disable(logging.WARNING)
from freqtrade.enums import RunMode
from freqtrade.exchange import Exchange
from freqtrade.optimize.backtesting import Backtesting

strat, pairs, tr = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
UD = Path("/home/claude/ft/user_data")
def mk(p):
    b, q = p.split("/")
    return {"id": b + q, "symbol": p, "base": b, "quote": q, "active": True, "spot": True, "type": "spot", "margin": False,
            "swap": False, "future": False, "option": False, "contract": False, "linear": None, "inverse": None, "settle": None,
            "contractSize": None, "precision": {"price": 1e-10, "amount": 1e-10}, "info": {},
            "limits": {"amount": {"min": None, "max": None}, "cost": {"min": 5.0, "max": None}, "price": {"min": None, "max": None},
                       "leverage": {"min": 1, "max": 1}}}
markets = {p: mk(p) for p in pairs}
cfg = {"strategy": strat, "strategy_path": str(UD / "strategies"), "user_data_dir": UD, "datadir": UD / "data" / "binance",
       "runmode": RunMode.BACKTEST, "stake_currency": "USDT", "stake_amount": 100, "dry_run": True, "dry_run_wallet": 1e9,
       "max_open_trades": -1, "timerange": tr, "fee": 0.001, "trading_mode": "spot", "margin_mode": "", "candle_type_def": "spot",
       "dataformat_ohlcv": "feather", "export": "none", "position_stacking": False, "enable_protections": False,
       "exchange": {"name": "binance", "pair_whitelist": pairs, "pair_blacklist": [], "ccxt_config": {}, "ccxt_async_config": {}},
       "pairlists": [{"method": "StaticPairList"}], "entry_pricing": {"price_side": "same", "use_order_book": False, "price_last_balance": 0.0},
       "exit_pricing": {"price_side": "same", "use_order_book": False}, "unfilledtimeout": {"entry": 10, "exit": 10},
       "order_types": None, "bot_name": "x", "internals": {}, "original_config": {}, "backtest_cache": "none",
       "tradable_balance_ratio": 1.0, "cancel_open_orders_on_exit": False}
cfg.pop("order_types")
with patch.object(Exchange, "_init_ccxt", MagicMock(return_value=MagicMock())), \
     patch.object(Exchange, "reload_markets", MagicMock()), patch.object(Exchange, "_load_async_markets", MagicMock()), \
     patch.object(Exchange, "validate_config", MagicMock()), patch.object(Exchange, "validate_timeframes", MagicMock()), \
     patch.object(Exchange, "markets", PropertyMock(return_value=markets)), \
     patch.object(Exchange, "precisionMode", PropertyMock(return_value=4)), \
     patch.object(Exchange, "precision_mode_price", PropertyMock(return_value=4)), \
     patch.object(Exchange, "get_fee", MagicMock(return_value=0.001)):
    bt = Backtesting(cfg); bt._set_strategy(bt.strategylist[0])
    data, timerange = bt.load_bt_data()
    min_date, max_date = data[pairs[0]]["date"].min(), data[pairs[0]]["date"].max()
    pre = bt.strategy.advise_all_indicators(data)
    res = bt.backtest(processed=pre, start_date=timerange.startdt, end_date=timerange.stopdt)
    t = res["results"]
    out = t[["pair", "open_date", "close_date", "open_rate", "close_rate", "exit_reason"]]
    out.to_csv(f"/home/claude/crypto-bot/research/experiments/TEAMD-freqtrade-original/crosscheck/ft_{strat}.csv", index=False)
    print(strat, "freqtrade trades:", len(out)); print(out["exit_reason"].value_counts().to_dict())
