import matplotlib.pyplot as plt
import matplotlib.dates as md
from backtest import ROOT, csv, date
with open(ROOT/'results/daily.csv') as f:
    data=list(csv.DictReader(f))
for period in ['all','2018']:
    fig,ax=plt.subplots(figsize=(8,4))
    for rule,color in zip(['Hold','SMA5/20','SMA20/60'],['#535665','#007971','#c04914']):
        a=[r for r in data if r['period']==period and r['rule']==rule]
        ax.plot([date.fromisoformat(r['date']) for r in a],[float(r['equity'])/1000 for r in a],label=rule,color=color,lw=1.6)
    ax.xaxis.set_major_locator(md.MonthLocator(interval=4 if period=='all' else 2))
    ax.xaxis.set_major_formatter(md.DateFormatter('%m.%Y'))
    ax.set_ylabel('Капитал, тыс. долл. США')
    ax.grid(alpha=.22)
    ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.15))
    fig.tight_layout()
    fig.savefig(ROOT/'results'/f'{period}.png',dpi=190)

with open(ROOT/'results/summary.csv') as f:
    summary=list(csv.DictReader(f))
rules=['Hold','Momentum30','SMA10/50','SMA5/20','SMA20/60']
for key,unit,scale in [('final_usd','Конечный капитал, тыс. долл. США',1000),('drawdown_pct','Максимальная просадка, %',1)]:
    fig,ax=plt.subplots(figsize=(8,4.2))
    for lag,col in [(1,'#193f61'),(2,'#ac491c')]:
        vals=[float(next(r[key] for r in summary if r['period']=='all' and r['fee']=='0.001' and int(r['lag'])==lag and r['rule']==rule))/scale for rule in rules]
        bars=ax.barh([i+(lag-1.5)*.37 for i in range(5)],vals,.33,color=col,label=['Одни сутки','Двое суток'][lag-1])
        ax.bar_label(bars,labels=[f'{v:.2f}'.replace('.',',') for v in vals],padding=4)
    ax.set_yticks(range(5),rules)
    ax.invert_yaxis()
    ax.set_xlim(0,760 if scale>1 else 110)
    ax.set_xlabel(unit)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False)
    ax.set_axisbelow(True)
    ax.grid(axis='x',alpha=.2)
    fig.tight_layout()
    fig.savefig(ROOT/'results'/f'{key}.png',dpi=180)
