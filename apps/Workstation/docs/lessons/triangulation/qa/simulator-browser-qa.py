"""Serve a QA-only instrumented copy. The deliverable has no server dependency."""
import argparse
import hashlib
import json
import re
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

parser=argparse.ArgumentParser();parser.add_argument('artifact',type=Path);parser.add_argument('--port',type=int,default=8767)
args=parser.parse_args();root=args.artifact.resolve()
checks=Path(__file__).with_name('simulator-browser-checks.js').read_text()
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def do_GET(self):
        if urlsplit(self.path).path=='/qa':
            injection='<script src="/qa-checks.js" defer></script>'
            payload=(root/'triangulation.html').read_text().replace('</head>',injection+'</head>').encode()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload);return
        if urlsplit(self.path).path=='/qa-checks.js':
            payload=Path(__file__).with_name('simulator-browser-checks.js').read_text().encode();self.send_response(200);self.send_header('Content-Type','application/javascript; charset=utf-8');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload);return
        return super().do_GET()
    def do_POST(self):
        if self.path!='/__report__':self.send_error(404);return
        data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        data['artifact_sha256']=hashlib.sha256((root/'triangulation.html').read_bytes()).hexdigest()
        safe=re.sub('[^a-z0-9_-]','-',data['case'])
        (root/'qa'/f'{safe}.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
        print(json.dumps({'case':safe,'passed':data['passed'],'checks':len(data['checks']),'failures':data['failures']},ensure_ascii=False),flush=True)
        self.send_response(204);self.end_headers()
    def log_message(self,*a):pass
print(f'Simulator QA on http://127.0.0.1:{args.port}',flush=True)
ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
