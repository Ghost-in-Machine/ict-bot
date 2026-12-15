from pathlib import Path
import pandas as pd
from .candles import validate_candles
def load_csv(path,timezone="UTC"):return validate_candles(pd.read_csv(Path(path)),timezone)
def load_mt5_rates(symbol,timeframe="M1",count=10000):
    try:import MetaTrader5 as mt5
    except ImportError as e:raise RuntimeError("Install optional MT5 dependency") from e
    if not mt5.initialize():raise RuntimeError("MT5 initialize failed")
    try:
        rates=mt5.copy_rates_from_pos(symbol,getattr(mt5,"TIMEFRAME_"+timeframe),0,count)
        if rates is None:raise RuntimeError("MT5 rates unavailable")
        d=pd.DataFrame(rates);d["timestamp"]=pd.to_datetime(d.time,unit="s",utc=True)
        return validate_candles(d[["timestamp","open","high","low","close","tick_volume"]].rename(columns={"tick_volume":"volume"}))
    finally:mt5.shutdown()
