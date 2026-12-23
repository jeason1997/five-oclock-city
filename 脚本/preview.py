"""仅在本机预览单文件页面。闲置四小时后结束，不公开目录。"""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from time import monotonic
import sys
page=Path(__file__).resolve().parent.parent/'街区漫游.html'
last=monotonic()
class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        global last
        if self.path.split('?')[0] not in ('/', '/index.html'):
            self.send_error(404)
            return
        last=monotonic()
        data=page.read_bytes()
        self.send_response(200)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type','text/html; charset=UTF-8')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self,*args):
        pass
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 17356),Preview) as server:
        server.timeout=30
        while monotonic()-last<14400:
            server.handle_request()

