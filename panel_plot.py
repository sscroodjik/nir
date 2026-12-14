import csv
from engine import ROOT,ASSETS,RULES
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
with (ROOT/'results/panel.csv').open() as f:
    data=[r for r in csv.DictReader(f) if r['fee']=='0.001' and r['lag']=='1']
fig,ax=plt.subplots(figsize=(10.5,4.4))
years=['2021','2022','2023','2024','2025','all']
cells=[]
for a in ASSETS:
    cells.append([max((r for r in data if r['asset']==a and r['period']==y),key=lambda r:float(r['ret'])) for y in years])
ax.imshow([[RULES.index(r['rule']) for r in row] for row in cells],cmap=ListedColormap(['#dce7f1','#ffd7ad','#d5d4fb','#edf4ed','#f9dbe5','#e7e5cd','#a2e3cf','#b0d5f3']),vmin=0,vmax=7,aspect='auto')
for i,row in enumerate(cells):
    for j,r in enumerate(row):
        ax.text(j,i,r['rule']+'\n'+format(float(r['ret']),'+.1f').replace('.',',')+' %',va='center',ha='center',color='#17394b',fontsize=11)
ax.set_xticks(range(6),years[:-1]+['2021–2025'])
ax.set_yticks(range(5),ASSETS)
ax.xaxis.tick_top()
ax.tick_params(length=0,pad=8,labelsize=12)
for side in ax.spines.values():side.set_visible(False)
for i in range(5):ax.axvline(i+.5,color='white',lw=2 if i!=4 else 6)
for i in range(4):ax.axhline(i+.5,color='white',lw=2)
fig.tight_layout()
fig.savefig(ROOT/'results/panel.png',dpi=180)
