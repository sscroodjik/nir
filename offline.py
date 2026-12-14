"""Generate an interactive standalone viewer of precomputed reference runs."""
import json
from engine import ASSETS,RULES,market,simulate,ROOT
html=(ROOT/'web/index.html').read_text()
runs={}
for asset in ASSETS:
    for lag in (1,2):
        results=[simulate(market(asset),r,'2021-01-01','2025-12-31',lag=lag) for r in RULES]
        dates=results[0]['dates']
        for result in results:
            del result['dates']
            for key in ('dd','values'):
                result[key]=[round(x,4) for x in result[key]]
        runs[asset+str(lag)]=sorted(results,key=lambda r:r['stats']['final'],reverse=True)
html=html.replace('<option value="CSV">Свой CSV</option>','').replace('Параметры расчёта','Готовые расчёты').replace('Запустить расчёт','Показать выборку')
for f in ['start','end','fee','capital']:
    html=html.replace('id="'+f+'"','disabled id="'+f+'"')
html=html.replace('<details><summary>История запусков','<details hidden><summary>История запусков').replace('Лаборатория торговых стратегий','Автономный просмотр').replace('Одна позиция без плеча.','Для изменения дат, комиссии и капитала запустите app.py.').replace('<a href="/panel.csv" download>Все 960 расчётов ↓</a>','<span style="margin-left:auto">2021–2025 · 5 рынков</span>')
a=html.index("let res=await fetch")
b=html.index("params=p;show()",a)
html=html[:a]+"""if(!p.rules.length)throw Error('Выберите стратегии');
data={dates:days,history:[],results:runs[p.asset+p.lag].filter(r=>p.rules.includes(r.stats.rule))};"""+html[b:]
html=html.replace('<script>', '<script>const days='+json.dumps(dates)+',runs='+json.dumps(runs,separators=(',',':'),allow_nan=False)+';\n')
(ROOT/'dashboard.html').write_text(html,encoding='utf8')
