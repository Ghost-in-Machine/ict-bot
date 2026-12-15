class RiskManager:
    def __init__(self,c):
        self.cfg=c; self.equity=float(c["initial_equity"]); self.day_start=self.equity; self.day=None; self.trades_today=0; self.peak=self.equity; self.kill=bool(c.get("manual_kill_switch",False))
    def new_day(self,day):
        if self.day!=day:self.day=day; self.day_start=self.equity; self.trades_today=0
    def allowed(self,open_positions):
        if self.kill or open_positions>=self.cfg["max_open_positions"] or self.trades_today>=self.cfg["max_trades_per_day"]:return False
        if self.day_start-self.equity>=self.day_start*self.cfg["max_daily_loss_fraction"]:return False
        if self.peak-self.equity>=self.peak*self.cfg["max_drawdown_fraction"]:self.kill=True;return False
        return True
    def size(self,entry,stop,contract_size=100):
        dist=abs(entry-stop)
        return self.equity*self.cfg["risk_per_trade"]/(dist*contract_size) if dist>0 else 0
    def record_trade(self,pnl):
        self.equity+=pnl; self.peak=max(self.peak,self.equity); self.trades_today+=1
