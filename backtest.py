"""Daily all-in / all-out backtest. Python 3.10+."""
import csv
from datetime import date, timedelta
from pathlib import Path
from math import isfinite
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parent
RULES = ('Hold','SMA10/50','SMA5/20','SMA20/60','Momentum30')

def read(path):
    data = []
    with open(path, encoding='utf8') as f:
        for row in csv.DictReader(f):
            d, p = date.fromisoformat(row['date']), float(row['price'])
            if not isfinite(p) or p <= 0 or (data and d-data[-1][0]!=timedelta(days=1)):
                raise ValueError(f'Invalid daily observation: {d}')
            data.append((d,p))
    return data

def signal(history, rule):
    if rule == 'Hold':
        return True
    if rule == 'Momentum30':
        return history[-1] > history[-31]
    if not rule.startswith('SMA'):
        raise ValueError(rule)
    short, long = map(int,rule[3:].split('/'))
    if not 0 < short < long <= len(history):
        raise ValueError('Check SMA windows')
    return mean(history[-short:]) > mean(history[-long:])

def run(data, start, end, rule, fee=.001, lag=1):
    if not 0<=fee<1 or lag<1:
        raise ValueError('Check fee and lag')
    prices = [p for d,p in data]
    dates = [d for d,p in data]
    first, last = dates.index(start), dates.index(end)
    if first-lag+1<60 or first>=last:
        raise ValueError('Insufficient history')
    cash, qty, peak, prev = 10000., 0., 10000., 10000.
    curve, orders, returns = [], [], []
    for i in range(first,last+1):
        p = prices[i]
        target = i<last and signal(prices[:i-lag+1],rule)
        if target != bool(qty):
            if target:
                qty = cash/(p*(1+fee))
                cash = 0.
                volume = qty
            else:
                volume = qty
                cash = qty*p*(1-fee)
                qty = 0.
            orders.append([dates[i], 'buy' if target else 'sell',p,volume,volume*p*fee])
        value = cash+qty*p
        peak = max(peak,value)
        curve.append([dates[i],value,100*(1-value/peak),int(bool(qty))])
        returns.append(value/prev-1)
        prev = value
    sd = stdev(returns)
    return [100*(prev/10000-1),max(r[2] for r in curve),
            mean(returns)/sd*365**.5 if sd else '',len(orders)//2,
            sum(r[-1] for r in orders),prev,sum(r[-1] for r in curve)],curve,orders

def write(path, header, rows):
    with open(path,'w',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow(header.split())
        writer.writerows(rows)

def main():
    data=read(ROOT/'eth.csv')
    out=ROOT/'results'
    out.mkdir(exist_ok=True)
    stats, daily, trades = [], [], []
    for period,a,b in [('all',2017,2018),('2017',2017,2017),('2018',2018,2018)]:
        for rule in RULES:
            for fee,lag in [(0,1),(.001,1),(.003,1),(.001,2)]:
                values,c,t=run(data,date(a,1,1),date(b,12,31),rule,fee,lag)
                stats.append([period,rule,fee,lag,*values])
                if fee==.001 and lag==1:
                    daily.extend([[period,rule,*r] for r in c])
                    trades.extend([[period,rule,*r] for r in t])
    write(out/'summary.csv','period rule fee lag return_pct drawdown_pct sharpe cycles fees_usd final_usd days_long',stats)
    write(out/'daily.csv','period rule date equity drawdown_pct long',daily)
    write(out/'trades.csv','period rule date side price quantity fee_usd',trades)

if __name__=='__main__':
    main()
