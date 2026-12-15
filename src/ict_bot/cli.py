import json
from pathlib import Path
import typer
from rich import print
from .config import load_config
from .market_data import load_csv
from .backtest import run_backtest
from .reporting import metrics,report_file,baseline_returns
app=typer.Typer(no_args_is_help=True)
@app.command()
def backtest(config:str=typer.Option("config/backtest.yaml"),data:str=typer.Option(...)):
    c=load_config(config);b=load_csv(data,c["data"]["timezone"]);t,a,state=run_backtest(b,c)
    result=metrics(t,c["risk"]["initial_equity"],c["backtest"]["min_trades_for_interpretation"]);result["account_state"]=state;result["baseline"]=baseline_returns(b,c["costs"])
    Path(c["backtest"]["output_dir"]).mkdir(exist_ok=True);Path(c["backtest"]["output_dir"],"summary.json").write_text(json.dumps(result,indent=2,default=str));print(result)
@app.command()
def paper(config:str=typer.Option("config/paper_mt5.yaml"),data:str=typer.Option(...)):
    c=load_config(config)
    if c["mode"]!="paper":raise typer.BadParameter("Paper command requires mode: paper")
    t,a,state=run_backtest(load_csv(data,c["data"]["timezone"]),c);print({"offline_paper_replay":True,"trades":len(t),"state":state})
@app.command()
def report(input:str=typer.Option(...),initial_equity:float=10000,min_trades:int=30):print(report_file(input,initial_equity,min_trades))
