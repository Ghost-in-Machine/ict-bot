import pandas as pd
def metrics(t,initial_equity=10000,min_trades=30):
    if t.empty:return {"trade_count":0,"warning":f"Sample too small (<{min_trades}); no trades"}
    p=t.pnl.astype(float);w=p[p>0];l=p[p<=0];eq=initial_equity+p.cumsum();dd=(eq-eq.cummax())/eq.cummax()
    o={"trade_count":len(p),"wins":len(w),"losses":len(l),"win_rate":len(w)/len(p),"net_profit":p.sum(),"expectancy":p.mean(),"max_drawdown_fraction":abs(dd.min()),"profit_factor":w.sum()/abs(l.sum()) if l.sum() else None}
    if len(p)<min_trades:o["warning"]=f"Sample too small for interpretation (<{min_trades})"
    for k in ("instrument","session","timeframe"):
        if k in t:o["by_"+k]=t.groupby(k).pnl.agg(["count","sum","mean"]).to_dict("index")
    return o
def baseline_returns(base,costs):
    if len(base)<2:return {"trade_count":0}
    vals=[(base.close.iloc[min(i+1,len(base)-1)]-base.open.iloc[i])*(1 if (i//60)%2==0 else -1) for i in range(0,len(base)-1,60)]
    return {"trade_count":len(vals),"gross_points":sum(vals),"note":"Unlevered alternating-direction point baseline"}
def report_file(path,initial_equity=10000,min_trades=30):return metrics(pd.read_csv(path),initial_equity,min_trades)
