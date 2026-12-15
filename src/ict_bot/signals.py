from datetime import time
from .indicators import confirmed_swings,structure_bias
def session_ok(ts,sessions):
    t=ts.time()
    for s in sessions:
        a=time.fromisoformat(s["start"]); b=time.fromisoformat(s["end"])
        if (a<=t<b) if a<b else (t>=a or t<b):return True
    return False
def liquidity_sweep(df,direction,tick,min_ticks,left=2,right=2):
    h,l=confirmed_swings(df,left,right)
    if direction=="bullish" and len(l):
        p=l.iloc[-1].price; r=df.iloc[-1]; return bool(r.low<=p-min_ticks*tick and r.close>p)
    if direction=="bearish" and len(h):
        p=h.iloc[-1].price; r=df.iloc[-1]; return bool(r.high>=p+min_ticks*tick and r.close<p)
    return False
def fvg(df,direction,tick,min_ticks):
    if len(df)<3:return False
    a,c=df.iloc[-3],df.iloc[-1]
    return c.low-a.high>=min_ticks*tick if direction=="bullish" else a.low-c.high>=min_ticks*tick
def mss(df,direction,left=2,right=2):
    h,l=confirmed_swings(df,left,right)
    if len(df)<2:return False
    if direction=="bullish" and len(h) and len(l)>=2:return df.iloc[-1].close>h.iloc[-1].price and l.iloc[-1].price<l.iloc[-2].price
    if direction=="bearish" and len(l) and len(h)>=2:return df.iloc[-1].close<l.iloc[-1].price and h.iloc[-1].price>h.iloc[-2].price
    return False
def dealing_range_ok(df,direction,price,discount=.5,premium=.5,left=2,right=2):
    h,l=confirmed_swings(df,left,right)
    if h.empty or l.empty:return False
    top,bottom=h.iloc[-1].price,l.iloc[-1].price
    if top<=bottom:return False
    pos=(price-bottom)/(top-bottom)
    return pos<=discount if direction=="bullish" else pos>=premium
def evaluate_signal(f,ts,cfg):
    s=cfg["strategy"]; left=s["swing_left"]; right=s["swing_right"]
    b4=structure_bias(f["4h"],left,right); b1=structure_bias(f["1h"],left,right)
    d=b4 if b4==b1 and b4!="neutral" else "neutral"
    a={"htf_4h_bias":b4,"htf_1h_bias":b1,"htf_agreement":d!="neutral"}
    if d=="neutral":return None,a
    m15,m5,m1=f["15m"],f["5m"],f["1m"]
    a.update(mss_15m=mss(m15,d,left,right),sweep_15m=liquidity_sweep(m15,d,s["tick_size"],s["min_sweep_ticks"],left,right),
      sweep_5m=liquidity_sweep(m5,d,s["tick_size"],s["min_sweep_ticks"],left,right),fvg_5m=fvg(m5,d,s["tick_size"],s["min_fvg_ticks"]),
      dealing_range=dealing_range_ok(f["1h"],d,float(m1.iloc[-1].close),s["discount_fraction"],s["premium_fraction"],left,right),
      session=session_ok(ts,s["sessions_utc"]),entry_trigger_1m=bool(len(m1)>1 and (m1.iloc[-1].close>m1.iloc[-2].high if d=="bullish" else m1.iloc[-1].close<m1.iloc[-2].low)))
    req=[a["htf_agreement"],a["dealing_range"],a["entry_trigger_1m"]]
    if s["require_mss"]:req.append(a["mss_15m"])
    if s["require_sweep"]:req.append(a["sweep_15m"] or a["sweep_5m"])
    if s["require_fvg"]:req.append(a["fvg_5m"])
    if s["require_session"]:req.append(a["session"])
    a["all_required_pass"]=all(req); return (d if all(req) else None),a
