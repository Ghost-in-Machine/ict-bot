from ict_bot.risk import RiskManager
def make():return RiskManager({"initial_equity":10000,"risk_per_trade":.01,"max_daily_loss_fraction":.02,"max_drawdown_fraction":.2,"max_open_positions":1,"max_trades_per_day":3})
def test_fixed_fraction_decreases_after_loss():
    r=make();a=r.size(100,90,1);r.record_trade(-1000);assert r.size(100,90,1)<a
def test_daily_loss():
    r=make();r.new_day("d");r.record_trade(-201);assert not r.allowed(0)
