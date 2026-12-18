from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.request import build_opener,ProxyHandler,Request
import json,webbrowser
host='127.0.0.1:8765'
url='http://'+host
def ollama(path,data=None):
    req=Request('http://127.0.0.1:11434/api/'+path,None if data is None else json.dumps(data).encode(),{'Content-Type':'application/json'})
    with build_opener(ProxyHandler({})).open(req,timeout=180) as r:
        return json.load(r)
class App(BaseHTTPRequestHandler):
    def send(self,b,t='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',t)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host')!=host or self.path!='/':return self.send_error(404)
        self.send(Path(__file__).with_name('index.html').read_bytes(),'text/html; charset=utf-8')
    def do_POST(self):
        if self.headers.get('Host')!=host or self.headers.get('Origin')!=url or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<100000:return self.send_error(400)
            q=json.loads(self.rfile.read(n))
            names=[m['name'] for m in ollama('tags')['models'] if not m.get('remote_host') and 'cloud' not in m['name'].lower()]
            if self.path=='/models':res=names
            elif self.path=='/chat' and q['model'] in names and isinstance(q['prompt'],str):
                res=ollama('chat',dict(model=q['model'],stream=False,format='json',options={'temperature':0},messages=[dict(role='user',content=q['prompt'])]))
            else:return self.send_error(400)
            self.send(json.dumps(res).encode())
        except Exception:self.send_error(502)
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8765),App)
    print(url,' | Ctrl+C para sair')
    webbrowser.open(url)
    server.serve_forever()
