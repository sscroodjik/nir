"""Local web app. History stores settings and aggregate results, not CSV uploads."""
import io,json,sqlite3,os
from contextlib import closing
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from engine import ROOT,market,parse,simulate,RULES,ASSETS,HOURS

DB=ROOT/'history.sqlite3'
def history(record=None):
    with closing(sqlite3.connect(DB)) as con:
        con.execute('CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, payload TEXT)')
        if record:
            con.execute('INSERT INTO runs(payload) VALUES (?)',(json.dumps(record,allow_nan=False),))
            con.commit()
        return [json.loads(r[0]) for r in con.execute('SELECT payload FROM runs ORDER BY id DESC LIMIT 10')]

def execute(q):
    asset=q['asset']
    frame=q['frame'] if asset=='CSV' else '1d'
    if frame not in HOURS:raise ValueError('Шаг не поддерживается')
    data=parse(io.StringIO(q['csv'].lstrip('\ufeff')),frame) if asset=='CSV' else market(asset)
    selected=[r for r in RULES if r in q['rules']]
    if not selected:raise ValueError('Выберите хотя бы одно правило')
    args=dict(start=q['start'],end=q['end'],fee=float(q['fee'])/100,
              lag=int(q['lag']),capital=float(q['capital']),frame=frame)
    results=[simulate(data,r,**args) for r in selected]
    results.sort(key=lambda r:r['stats']['final'],reverse=True)
    record=dict(asset=asset,**args,stats=[r['stats'] for r in results])
    dates=results[0]['dates']
    for r in results: del r['dates']
    return dict(results=results,dates=dates,history=history(record))

class Handler(BaseHTTPRequestHandler):
    def send(self,b,mime='application/json',status=200):
        if not isinstance(b,bytes): b=json.dumps(b,allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':return self.send((ROOT/'web/index.html').read_bytes(),'text/html')
        if self.path=='/history':return self.send(history())
        if self.path=='/panel.csv':return self.send((ROOT/'results/panel.csv').read_bytes(),'text/csv')
        self.send_error(404)
    def do_POST(self):
        if self.path!='/run' or self.headers.get_content_type()!='application/json':
            return self.send_error(400)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=4000000:raise ValueError('Превышен размер запроса 4 МБ')
            self.send(execute(json.loads(self.rfile.read(n))))
        except (ValueError,TypeError,KeyError,OverflowError,ZeroDivisionError) as e:
            self.send(dict(error=str(e)),status=400)

if __name__=='__main__':
    addr=(os.getenv('HOST','127.0.0.1'),int(os.getenv('PORT','8501')))
    print('http://%s:%s'%addr,flush=True)
    ThreadingHTTPServer(addr,Handler).serve_forever()
