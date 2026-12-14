"""Optional Binance public spot candles. Timestamps denote UTC bar opening."""
import argparse,csv,json,time
from datetime import datetime,timezone
from urllib.request import urlopen
from urllib.parse import urlencode
from engine import ROOT,HOURS,ASSETS

def download(asset,frame,start,end):
    step=HOURS[frame]*3600000
    ms=lambda s:int(datetime.strptime(s,'%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp()*1000)
    t=ms(start)-61*step
    stop=ms(end)+86400000
    if not t<ms(start)<stop<=time.time()*1000 or (stop-t)//step>60000:
        raise ValueError('Укажите завершённые дни и не более 60 000 баров')
    rows=[]
    while t<stop:
        params=urlencode(dict(symbol=asset+'USDT',interval=frame,startTime=t,endTime=stop-1,limit=1000))
        with urlopen('https://api.binance.com/api/v3/klines?'+params,timeout=25) as f:
            bars=json.load(f)
        if not bars:raise ValueError('Нет данных')
        for bar in bars:
            if bar[0]!=t or t>=stop:raise ValueError('Пропуск в календаре')
            rows.append([datetime.fromtimestamp(t/1000,timezone.utc).strftime('%Y-%m-%dT%H:%M'),bar[4]])
            t+=step
        time.sleep(.25)
    path=ROOT/f'{asset}USDT_{frame}_{start}_{end}.csv'
    with path.open('w',newline='') as f:
        csv.writer(f).writerows([['date','price'],*rows])
    print(path)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('asset',choices=ASSETS+('SOL',))
    ap.add_argument('frame',choices=HOURS)
    ap.add_argument('start')
    ap.add_argument('end')
    download(**vars(ap.parse_args()))
