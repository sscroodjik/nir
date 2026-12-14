"""Generate the four architecture figures in PNG and SVG."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams['svg.fonttype']='none'
out=Path(__file__).parent/'results'
out.mkdir(exist_ok=True)
ink='#183748'
edge='#416476'
colors=['#edf2f4','#c3d9e3','#d8eae1','#f5e4d7']
def start(h):
    global ax,fig
    fig,ax=plt.subplots(figsize=(10,h))
    fig.subplots_adjust(0,0,1,1)
    ax.set(xlim=(0,10),ylim=(h,0))
    ax.axis('off')
def box(x,y,w,t,c=0,h=1):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=0.13',fc=colors[c],ec=edge,lw=1.4))
    ax.text(x,y,t,ha='center',va='center',fontsize=14,color=ink,linespacing=1.25)
def arr(*points):
    for a,b in zip(points[:-2],points[1:-1]):
        ax.plot([a[0],b[0]],[a[1],b[1]],color=edge,lw=1.6)
    ax.annotate('',xy=points[-1],xytext=points[-2],arrowprops=dict(arrowstyle='-|>',mutation_scale=16,color=edge,lw=1.6,shrinkA=0,shrinkB=0))
def note(x,y,t):
    ax.text(x,y,t,ha='center',va='center',fontsize=12.5,color=ink,bbox=dict(facecolor='white',pad=1,edgecolor='none'))
def save(name):
    for ext in ['png','svg']:fig.savefig(out/(name+'.'+ext),dpi=185)
    plt.close(fig)
start(5.4)
box(5,.6,4.4,'1. Запуск эксперимента\nmain · параметры серии',1)
box(2.35,2.7,4.2,'2. Слой данных\nread · проверка дат и цен')
box(7.65,2.7,4.2,'3. Расчётный слой\nrun · signal · учёт позиции',1)
box(7.65,4.8,4.2,'4. Сохранение результатов\nwrite · сводка и журналы')
box(2.35,4.8,4.2,'5. Представление результатов\nplots.py · графики и диаграммы',2)
arr((5,1.1),(5,1.6),(2.35,1.6),(2.35,2.2))
arr((5,1.6),(7.65,1.6),(7.65,2.2))
note(2.35,1.49,'Путь к файлу');note(7.65,1.49,'Условия опыта')
arr((4.45,2.7),(5.55,2.7));note(5,2.45,'Цены')
arr((7.65,3.2),(7.65,4.3));note(7.65,3.75,'Показатели и операции')
arr((5.55,4.8),(4.45,4.8));note(5,4.55,'CSV')
save('layers')
start(6.6)
box(5,.65,6.8,'2. Управление\nПравила стратегий, период, комиссия, задержка')
box(1.33,3.3,2.5,'1. Вход\nДаты и цены\nETH/USD',0,1.6)
box(5,3.3,3.75,'3. Провести бэктест\nи сравнить результаты\nстратегий        A0',1,1.85)
box(8.67,3.3,2.5,'4. Выход\nСводка, журналы,\nдиаграммы',2,1.6)
box(5,5.95,6.8,'Механизмы\nИсследователь, Python, Matplotlib')
arr((2.58,3.3),(3.125,3.3));arr((6.875,3.3),(7.42,3.3))
arr((5,1.15),(5,2.375));arr((5,5.45),(5,4.225))
note(5,1.76,'Условия расчёта');note(5,4.86,'Средства выполнения')
note(.63,6.18,'A−0')
save('context')
start(7)
for y,t,c in [(.65,'1. Прочитать eth.csv и проверить ряд',0),(2.25,'2. Выбрать период, правило, комиссию и задержку',0),(3.85,'3. Выполнить run для каждого из 60 сценариев',1)]:
    box(5,y,8.1,t,c)
    if y<3:arr((5,y+.5),(5,y+1.1))
for x,t,u in [(1.72,'4а. summary.csv\n60 итогов','Все запуски'),(5,'4б. daily.csv\n7 300 оценок','Базовая серия'),(8.28,'4в. trades.csv\n216 операций','Базовая серия')]:
    box(x,5.65,3.12,t,2)
    arr((x,4.35),(x,5.15));note(x,4.75,u)
note(5,6.63,'5. По сводке и дневным оценкам построить четыре рисунка в plots.py')
save('pipeline')
start(8.4)
box(5,.65,6.4,'1. Прочитать цену дня t и состояние портфеля')
box(5,2.3,6.4,'2. Определить целевую позицию\nВ последний день цель всегда равна нулю',1)
arr((5,1.15),(5,1.8))
box(5,3.9,6.4,'3. Сравнить текущую позицию с целевой')
arr((5,2.8),(5,3.4))
for x,t,u,c in [(1.65,'4а. Купить ETH\nСписать комиссию','0 → 1',2),(5,'4б. Сохранить\nпозицию','0 → 0 или 1 → 1',0),(8.35,'4в. Продать ETH\nСписать комиссию','1 → 0',3)]:
    box(x,5.55,3.1,t,c)
    arr((max(2.2,min(x,7.8)),4.4),(x,5.05));note(x,4.73,u)
    arr((x,6.05),(x,6.55),(5,6.55),(5,7.05))
box(5,7.55,7.6,'5. Записать капитал и просадку\nПерейти к следующей дате или завершить расчёт',1)
save('position')
start(7.5)
box(5,.6,7.6,'1. Браузер · web/index.html\nРынок, даты, условия, набор стратегий',1)
box(5,2.5,7.6,'2. Локальный сервер · app.py\nПриём запроса и выбор источника данных')
arr((5,1.1),(5,2));note(5,1.55,'POST /run')
box(2.5,4.4,4.5,'3. Расчёт · engine.py\nСигналы, сделки, 12 метрик',1)
box(7.5,4.4,4.5,'4. История · SQLite\nПараметры и итоговые оценки')
arr((2.5,3),(2.5,3.9));note(2.5,3.45,'Цены и настройки')
arr((4.75,4.4),(5.25,4.4))
box(5,6.6,8.5,'5. Ответ браузеру · JSON\nГрафик, сравнительная таблица, журнал, история',2)
arr((2.5,4.9),(2.5,6.1));arr((7.5,4.9),(7.5,6.1))
note(2.5,5.5,'Ряды и операции');note(7.5,5.5,'Последние 10 запусков')
save('web_flow')
