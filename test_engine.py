import io, unittest, tempfile,threading, json,csv
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from unittest.mock import patch
import app,engine,fetch
from engine import simulate,market,signals,RULES,ROOT
from datetime import datetime,timedelta
from pathlib import Path

class Research(unittest.TestCase):
    def test_calendar(self):
        for asset in engine.ASSETS:
            dates,p=market(asset)
            self.assertEqual((len(p),dates[61],dates[-1]),(1887,'2021-01-01','2025-12-31'))
    def test_hold(self):
        data=market('BTC')
        v=simulate(data,'Hold','2021-01-01','2025-12-31')
        self.assertAlmostEqual(v['values'][-1],10000*data[1][-1]/data[1][61]*.999/1.001)
    def test_prefix(self):
        p=market('ETH')[1]
        for rule in RULES:
            self.assertEqual(signals(p[:100],rule),signals(p,rule)[:100])
    def test_momentum(self):
        self.assertFalse(signals([5]*31,'Momentum')[-1])
        self.assertTrue(signals([5]*30+[6],'Momentum')[-1])
    def test_indicators(self):
        for rule in ['SMA','EMA','MACD','Donchian']:
            self.assertTrue(signals(list(range(1,81)),rule)[-1])
        for rule in ['RSI','Bollinger']:
            self.assertTrue(signals([100]*60+[30],rule)[-1])
            self.assertFalse(signals([100]*60+[30,1200],rule)[-1])
    def test_intraday(self):
        for h in [1,4]:
            rows=['date,price']+[(datetime(2025,1,1)+timedelta(hours=h*i)).isoformat()+',1' for i in range(120)]
            data=engine.parse(io.StringIO('\n'.join(rows)),str(h)+'h')
            self.assertEqual(len(data[0]),120)
            self.assertEqual(simulate(data,'Hold',data[0][80][:10],data[0][-1][:10],0,frame=str(h)+'h')['stats']['ret'],0)
    def test_invalid(self):
        with self.assertRaises(ValueError):engine.parse(io.StringIO('date,price\n2021-01-01,nan'),'1d')
        with self.assertRaises(ValueError):simulate(market('BTC'),'Hold','2020-11-02','2021-02-01')
    def test_closure(self):
        for rule in RULES:
            v=simulate(market('XRP'),rule,'2022-01-01','2022-12-31')
            self.assertEqual(len(v['orders'])%2,0)
            for i,o in enumerate(v['orders']):self.assertEqual(o[1],['BUY','SELL'][i%2])
    def test_panel(self):
        with open(ROOT/'results/panel.csv') as f:rows=list(csv.reader(f))[1:]
        self.assertEqual(len({tuple(r[:5]) for r in rows}),960)
    def test_fetch(self):
        with tempfile.TemporaryDirectory() as d,patch.object(fetch,'ROOT',Path(d)),patch.object(fetch,'urlopen') as op:
            t=1609459200000-61*86400000
            op.return_value=io.BytesIO(json.dumps([[t+i*86400000,0,0,0,'10'] for i in range(64)]).encode())
            fetch.download('SOL','1d','2021-01-01','2021-01-03')
            self.assertEqual(len(next(Path(d).glob('*.csv')).read_text().splitlines()),65)
    def test_http(self):
        with tempfile.TemporaryDirectory() as d,patch.object(app,'DB',Path(d)/'history.db'),app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler) as s:
            threading.Thread(target=s.serve_forever,daemon=True).start()
            base='http://127.0.0.1:'+str(s.server_port)
            def post(q):
                return json.load(urlopen(Request(base+'/run',json.dumps(q).encode(),{'Content-Type':'application/json'})))
            try:
                self.assertIn(b'canvas',urlopen(base).read())
                q=dict(asset='BNB',frame='1d',rules=RULES,start='2021-01-01',end='2025-12-31',lag=2,fee=.1,capital=10000)
                self.assertEqual(post(q)['results'][0]['stats']['rule'],'Donchian')
                q.update(asset='CSV',csv=(ROOT/'data/BTC.csv').read_text())
                self.assertEqual(len(post(q)['results']),8)
                self.assertEqual(len(json.load(urlopen(base+'/history'))),2)
                self.assertEqual(len(urlopen(base+'/panel.csv').read().splitlines()),961)
                q['rules']=[]
                with self.assertRaises(HTTPError):post(q)
            finally:s.shutdown()
