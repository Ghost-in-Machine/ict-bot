import pandas as pd
def confirmed_swings(df,left=2,right=2):
    x=df.reset_index(); highs=[]; lows=[]; tcol=x.columns[0]
    for i in range(left,len(x)-right):
        w=x.iloc[i-left:i+right+1]; h=x.iloc[i].high; l=x.iloc[i].low
        if h==w.high.max() and (w.high==h).sum()==1: highs.append({"pivot_time":x.iloc[i][tcol],"confirmed_time":x.iloc[i+right][tcol],"price":h})
        if l==w.low.min() and (w.low==l).sum()==1: lows.append({"pivot_time":x.iloc[i][tcol],"confirmed_time":x.iloc[i+right][tcol],"price":l})
    return pd.DataFrame(highs),pd.DataFrame(lows)
def structure_bias(df,left=2,right=2):
    h,l=confirmed_swings(df,left,right)
    if len(h)<2 or len(l)<2:return "neutral"
    if h.iloc[-1].price>h.iloc[-2].price and l.iloc[-1].price>l.iloc[-2].price:return "bullish"
    if h.iloc[-1].price<h.iloc[-2].price and l.iloc[-1].price<l.iloc[-2].price:return "bearish"
    return "neutral"
