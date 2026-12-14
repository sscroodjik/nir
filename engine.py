"""Close-only long/cash model. No exchange orders or network access."""
import csv
import math
import statistics as st
from datetime import datetime, timedelta
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
RULES=('Hold','SMA','EMA','RSI','MACD','Bollinger','Momentum','Donchian')
HOURS={'1d':24,'4h':4,'1h':1}
ASSETS=('BTC','ETH','BNB','XRP','DOT')

def parse(stream, frame):
    rows=csv.DictReader(stream)
    if rows.fieldnames!=['date','price']:
        raise ValueError('Ожидается заголовок date,price')
    dates,prices=[],[]
    step=timedelta(hours=HOURS[frame])
    for row in rows:
        day=datetime.fromisoformat(row['date'])
        x=float(row['price'])
        if day.tzinfo or not math.isfinite(x) or x<=0 or (dates and day-prev!=step):
            raise ValueError(f'Проверьте цену и шаг у строки {len(dates)+2}')
        if len(dates)>=60000:
            raise ValueError('Максимум 60 000 строк')
        dates.append(day.isoformat(timespec='minutes') if frame!='1d' else day.date().isoformat())
        prices.append(x)
        prev=day
    if len(dates)<63:
        raise ValueError('Нужно не менее 63 цен с учётом прогрева')
    return dates,prices

@lru_cache(maxsize=6)
def market(asset):
    if asset not in ASSETS: raise ValueError('Нет такого актива')
    with (ROOT/'data'/f'{asset}.csv').open() as f:
        return parse(f,'1d')

def ema(p,n):
    out=[p[0]]
    for x in p[1:]:
        out.append(out[-1]+2/(n+1)*(x-out[-1]))
    return out

def signals(p,rule):
    if rule not in RULES: raise ValueError('Правило не определено')
    if rule=='Hold': return [True]*len(p)
    if rule in ('EMA','MACD'):
        fast,slow=(10,50) if rule=='EMA' else (12,26)
        diff=[x-y for x,y in zip(ema(p,fast),ema(p,slow))]
        base=ema(diff,9) if rule=='MACD' else [0]*len(p)
        return [x>y for x,y in zip(diff,base)]
    out=[]
    state=False
    for i,x in enumerate(p):
        if rule=='SMA' and i>=49:
            state=sum(p[i-9:i+1])/10>sum(p[i-49:i+1])/50
        elif rule=='Momentum' and i>=30:
            state=x>p[i-30]
        elif rule=='RSI' and i>=14:
            delta=[p[j]-p[j-1] for j in range(i-13,i+1)]
            total=sum(map(abs,delta))
            rsi=100*sum(max(0,d) for d in delta)/total if total else 50
            if rsi<30: state=True
            if rsi>70: state=False
        elif rule=='Donchian' and i>=20:
            if x>max(p[i-20:i]): state=True
            if x<min(p[i-10:i]): state=False
        elif rule=='Bollinger' and i>=19:
            w=p[i-19:i+1]
            m=sum(w)/20
            sd=(sum((z-m)**2 for z in w)/20)**.5
            if x<m-2*sd: state=True
            if x>=m: state=False
        out.append(state)
    return out

def simulate(data,rule,start,end,fee=.001,lag=1,capital=10000,frame='1d',signal=None):
    dates,p=data
    if not (0<=fee<=.05 and lag in (1,2) and 1<=capital<=1e9):
        raise ValueError('Недопустимые параметры')
    a=next((i for i,t in enumerate(dates) if t[:10]>=start),len(dates))
    b=next((i for i,t in enumerate(dates) if t[:10]>end),len(dates))-1
    if a<61 or b<=a or start<dates[61][:10] or end>dates[-1][:10]:
        raise ValueError('Уточните даты. Для прогрева нужен 61 бар и минимум 2 бара для расчёта.')
    flags=signals(p,rule) if signal is None else signal
    cash=peak=prev=capital
    qty=fees=wins=held=0
    values,orders,returns,dd=[],[],[],[]
    for i in range(a,b+1):
        x=p[i]
        target=i<b and flags[i-lag]
        if bool(qty)!=target:
            if target:
                before=cash
                qty=volume=cash/(x*(1+fee))
                cash=0
            else:
                volume=qty
                cash=qty*x*(1-fee)
                wins+=cash>before
                qty=0
            cost=volume*x*fee
            fees+=cost
            orders.append([dates[i],'BUY' if target else 'SELL',x,volume,cost])
        v=cash+qty*x
        held+=bool(qty)
        peak=max(v,peak)
        values.append(v)
        dd.append(100*(1-v/peak))
        returns.append(v/prev-1)
        prev=v
    n=len(orders)//2
    annual=365*24/HOURS[frame]
    sd=st.stdev(returns)
    mean=st.mean(returns)
    downside=(sum(min(r,0)**2 for r in returns)/len(returns))**.5
    stats=dict(rule=rule,final=v,ret=100*(v/capital-1),mdd=max(dd),
               sharpe=mean/sd*annual**.5 if sd else None,
               sortino=mean/downside*annual**.5 if downside else None,
               volatility=sd*annual**.5*100,cycles=n,fees=fees,
               win=100*wins/n if n else None,exposure=100*held/len(values),
               best=max(returns)*100,worst=min(returns)*100)
    return dict(stats=stats,dates=dates[a:b+1],values=values,dd=dd,orders=orders)

def batch():
    rows=[]
    for asset in ASSETS:
        data=market(asset)
        for rule in RULES:
            flags=signals(data[1],rule)
            for period in ['all',*map(str,range(2021,2026))]:
                start,end=('2021','2025') if period=='all' else (period,period)
                for fee,lag in [(0,1),(.001,1),(.003,1),(.001,2)]:
                    result=simulate(data,rule,start+'-01-01',end+'-12-31',fee,lag,signal=flags)
                    rows.append(dict(asset=asset,period=period,fee=fee,lag=lag,**result['stats']))
    with (ROOT/'results'/'panel.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__': batch()
