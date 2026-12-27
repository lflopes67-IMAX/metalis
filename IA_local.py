"""METALIS • ponte opcional, somente em loopback."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from http.client import HTTPConnection
import json,webbrowser
HOST='127.0.0.1:8741'
class Handler(BaseHTTPRequestHandler):
 def reply(self,b,mime='application/json'):
  self.send_response(200)
  self.send_header('Content-Type',mime)
  self.send_header('Cache-Control','no-store')
  self.send_header('Content-Length',str(len(b)))
  self.end_headers()
  self.wfile.write(b)
 def do_GET(self):
  if self.headers.get('Host')!=HOST or self.path not in ['/', '/index.html']:return self.send_error(404)
  self.reply(Path(__file__).with_name('index.html').read_bytes(),'text/html; charset=utf-8')
 def do_POST(self):
  if self.headers.get('Host')!=HOST or self.headers.get('Origin')!='http://'+HOST or self.headers.get_content_type()!='application/json' or self.path not in ['/models','/chat']:return self.send_error(403)
  try:
   size=int(self.headers['Content-Length'])
   if not 0<size<=1000000:return self.send_error(413)
   data=json.loads(self.rfile.read(size))
   client=HTTPConnection('127.0.0.1',11434,timeout=180)
   if self.path=='/models':client.request('GET','/api/tags')
   else:
    model=data['model']
    if not isinstance(model,str) or 'cloud' in model.lower() or not isinstance(data['prompt'],str):return self.send_error(400)
    client.request('POST','/api/chat',json.dumps(dict(model=model,stream=False,messages=[dict(role='user',content=data['prompt'])])),{'Content-Type':'application/json'})
   resp=client.getresponse()
   if resp.status!=200:return self.send_error(502)
   result=json.loads(resp.read())
   if self.path=='/models':result=[m['name'] for m in result['models'] if 'cloud' not in m['name'].lower() and not m.get('remote_model')]
   self.reply(json.dumps(result).encode())
  except Exception:self.send_error(502)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',8741),Handler)
 print('METALIS em http://'+HOST+' | Ctrl+C para encerrar')
 webbrowser.open('http://'+HOST)
 try:server.serve_forever()
 except KeyboardInterrupt:server.server_close()
