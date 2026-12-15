import pandas as pd,pytest
from ict_bot.candles import validate_candles,resample_candles,visible
def sample(n=10):return pd.DataFrame({"timestamp":pd.date_range("2025-01-01",periods=n,freq="min",tz="UTC"),"open":[1.]*n,"high":[2.]*n,"low":[.5]*n,"close":[1.5]*n,"volume":[1]*n})
def test_resample_complete():
    y=resample_candles(validate_candles(sample()),"5min");assert y.iloc[0].complete
def test_duplicate_rejected():
    x=sample();x.loc[1,"timestamp"]=x.loc[0,"timestamp"]
    with pytest.raises(ValueError):validate_candles(x)
def test_no_lookahead():
    y=resample_candles(validate_candles(sample()),"5min");assert len(visible(y,pd.Timestamp("2025-01-01 00:04",tz="UTC")))==0
