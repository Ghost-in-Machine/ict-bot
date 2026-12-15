import pandas as pd
from ict_bot.signals import session_ok,fvg
def test_session():
    assert session_ok(pd.Timestamp("2025-01-01 08:00",tz="UTC"),[{"start":"07:00","end":"11:00"}])
    assert not session_ok(pd.Timestamp("2025-01-01 12:00",tz="UTC"),[{"start":"07:00","end":"11:00"}])
def test_fvg():
    d=pd.DataFrame({"high":[10,11,13],"low":[8,12,12.5],"close":[9,12.5,13]});assert fvg(d,"bullish",1,1)
