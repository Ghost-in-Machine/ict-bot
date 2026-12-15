from pathlib import Path
import yaml
REQUIRED={"mode","instrument","data","strategy","risk","costs","backtest"}
def load_config(path):
    c=yaml.safe_load(Path(path).read_text())
    if not isinstance(c,dict) or not REQUIRED.issubset(c): raise ValueError("Missing required config sections")
    if c["mode"] not in {"backtest","paper"}: raise ValueError("Only backtest and paper modes are allowed")
    forbidden={"password","secret","api_key","token","login"}
    def scan(x):
        if isinstance(x,dict):
            for k,v in x.items():
                if str(k).lower() in forbidden: raise ValueError("Credential-like config keys are prohibited")
                scan(v)
        elif isinstance(x,list):
            for v in x: scan(v)
    scan(c); r=c["risk"]; s=c["strategy"]; costs=c["costs"]
    if not 0<float(r["risk_per_trade"])<=.02: raise ValueError("risk_per_trade must be in (0,.02]")
    if not 0<float(r["max_daily_loss_fraction"])<=.10: raise ValueError("Invalid daily loss limit")
    if int(r["max_open_positions"])<1 or int(r["max_trades_per_day"])<1: raise ValueError("Limits must be positive")
    if float(r["take_profit_r"])<=0 or not 0<=float(costs["rejection_probability"])<1: raise ValueError("Invalid risk/cost parameter")
    if int(c["data"]["expected_base_minutes"])!=1: raise ValueError("1m base data is required")
    return c
