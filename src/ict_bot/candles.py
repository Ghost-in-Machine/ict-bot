import pandas as pd
TIMEFRAMES={"1m":"1min","5m":"5min","15m":"15min","1h":"1h","4h":"4h"}
def validate_candles(df, timezone="UTC"):
    need={"timestamp","open","high","low","close"}
    if not need.issubset(df.columns): raise ValueError(f"Missing columns: {need-set(df.columns)}")
    x=df.copy(); ts=pd.to_datetime(x.timestamp,errors="raise")
    if ts.dt.tz is None: ts=ts.dt.tz_localize(timezone)
    x["timestamp"]=ts.dt.tz_convert("UTC"); x=x.sort_values("timestamp").reset_index(drop=True)
    if x.timestamp.duplicated().any(): raise ValueError("Duplicate timestamps")
    for k in ["open","high","low","close"]: x[k]=pd.to_numeric(x[k],errors="raise")
    if not ((x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))).all(): raise ValueError("Invalid OHLC")
    if (x[["open","high","low","close"]]<=0).any().any(): raise ValueError("Prices must be positive")
    if "volume" not in x: x["volume"]=0
    return x.set_index("timestamp")
def resample_candles(base, rule, expected_base_minutes=1):
    a=base.resample(rule,label="left",closed="left",origin="start_day").agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),volume=("volume","sum"),count=("close","count"))
    expected=int(pd.Timedelta(rule).total_seconds()/60/expected_base_minutes)
    a["complete"]=a["count"].eq(expected); a=a.dropna(subset=["open","high","low","close"])
    a["bar_close"]=a.index+pd.Timedelta(rule); return a
def build_timeframes(base,expected_base_minutes=1):
    out={"1m":base.copy()}; out["1m"]["bar_close"]=out["1m"].index+pd.Timedelta(minutes=1); out["1m"]["complete"]=True
    for k,v in TIMEFRAMES.items():
        if k!="1m": out[k]=resample_candles(base,v,expected_base_minutes)
    return out
def visible(frame,t): return frame.loc[frame.bar_close<=t]
