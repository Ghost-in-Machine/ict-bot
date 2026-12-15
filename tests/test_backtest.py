import pandas as pd
from ict_bot.candles import build_timeframes
def test_1m_close_time():
    idx=pd.date_range("2025-01-01",periods=3,freq="min",tz="UTC");d=pd.DataFrame({"open":1.,"high":2.,"low":.5,"close":1.,"volume":0.},index=idx)
    assert build_timeframes(d)["1m"].bar_close.iloc[0]==idx[0]+pd.Timedelta(minutes=1)
