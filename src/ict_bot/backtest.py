from pathlib import Path
import pandas as pd
from .candles import build_timeframes,visible
from .signals import evaluate_signal
from .risk import RiskManager
from .execution.paper import PaperBroker
def run_backtest(base,cfg,output_dir=None):
    f=build_timeframes(base,cfg["data"]["expected_base_minutes"]);risk=RiskManager(cfg["risk"]);broker=PaperBroker(cfg["costs"]["rejection_probability"])
    trades=[];audits=[];pos=None;c=cfg["costs"];r=cfg["risk"];tick=cfg["strategy"]["tick_size"];one=f["1m"]
    for i in range(1,len(one)):
        ts=one.index[i];bar=one.iloc[i]
        if pos:
            px=why=None
            if pos["side"]=="long":
                if bar.low<=pos["stop"]:px,why=pos["stop"],"stop"
                elif bar.high>=pos["target"]:px,why=pos["target"],"target"
            else:
                if bar.high>=pos["stop"]:px,why=pos["stop"],"stop"
                elif bar.low<=pos["target"]:px,why=pos["target"],"target"
            if px is not None:
                pnl=(px-pos["entry"])*(1 if pos["side"]=="long" else -1)*pos["qty"]*c["lot_contract_size"]-2*c["fee_per_lot_per_side"]*pos["qty"]
                risk.record_trade(pnl);trades.append({**pos,"exit_time":ts,"exit":px,"pnl":pnl,"exit_reason":why});pos=None
        risk.new_day(ts.date())
        vf={k:visible(v,ts) for k,v in f.items()}
        for k in ("4h","1h","15m","5m"):vf[k]=vf[k][vf[k].complete]
        sig,a=evaluate_signal(vf,ts,cfg);audits.append({"timestamp":ts,"signal":sig,**a})
        if sig and pos is None and risk.allowed(0):
            ref=vf["5m"].iloc[-1] if len(vf["5m"]) else None
            if ref is None:continue
            raw=float(bar.open);stop=float(ref.low)-r["stop_buffer_ticks"]*tick if sig=="bullish" else float(ref.high)+r["stop_buffer_ticks"]*tick
            md=r["min_stop_ticks"]*tick;stop=min(stop,raw-md) if sig=="bullish" else max(stop,raw+md)
            qty=risk.size(raw,stop,c["lot_contract_size"])
            if qty<=0:continue
            entry=raw+(c["spread_ticks"]*tick/2+c["slippage_ticks"]*tick)*(1 if sig=="bullish" else -1)
            target=entry+abs(entry-stop)*r["take_profit_r"]*(1 if sig=="bullish" else -1)
            order={"side":"long" if sig=="bullish" else "short","entry":entry,"stop":stop,"target":target,"qty":qty}
            if broker.submit(order)["status"]=="filled":
                pos={**order,"signal_time":ts,"instrument":cfg["instrument"]};risk.trades_today+=1
    if pos is not None:
        px=float(one.iloc[-1].close);pnl=(px-pos["entry"])*(1 if pos["side"]=="long" else -1)*pos["qty"]*c["lot_contract_size"]-2*c["fee_per_lot_per_side"]*pos["qty"]
        risk.record_trade(pnl);trades.append({**pos,"exit_time":one.index[-1],"exit":px,"pnl":pnl,"exit_reason":"end_of_data"})
    td=pd.DataFrame(trades);ad=pd.DataFrame(audits);out=Path(output_dir or cfg["backtest"]["output_dir"]);out.mkdir(parents=True,exist_ok=True)
    td.to_csv(out/"latest_trades.csv",index=False);ad.to_csv(out/"signal_audit.csv",index=False)
    return td,ad,{"ending_equity":risk.equity,"initial_equity":cfg["risk"]["initial_equity"]}
