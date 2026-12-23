"""单页预览默认仅限本机。可指定局域网接口供同网段手机访问，闲置四小时后退出。"""
import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from ipaddress import IPv4Address,IPv4Interface,IPv4Network
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
from time import monotonic
from shutil import copyfileobj

page=Path(__file__).resolve().parent.parent/'街区漫游.html'
last=monotonic()

class LocalPreview(ThreadingHTTPServer):
    def verify_request(self,request,client_address):
        return IPv4Address(client_address[0]) in self.allowed

class Preview(BaseHTTPRequestHandler):
    def do_HEAD(self):
        global last
        if self.path.split('?')[0] not in ('/', '/index.html'):
            self.send_error(404)
            return
        last=monotonic()
        self.send_response(200)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type','text/html; charset=UTF-8')
        self.send_header('Content-Length',str(page.stat().st_size))
        self.end_headers()
        return True
    def do_GET(self):
        if self.do_HEAD():
            try:
                with page.open('rb') as src:
                    copyfileobj(src,self.wfile,256*1024)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass
    def log_message(self,*args):
        pass
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('port',type=int,nargs='?',default=17356)
    parser.add_argument('--lan',nargs='+',type=IPv4Interface,default=[],
                        help='指定一个或多个本机私有 IPv4 地址及前缀，例如 192.168.1.10/24')
    args=parser.parse_args()
    ranges=[IPv4Network(n) for n in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16')]
    with ExitStack() as stack:
        selector=stack.enter_context(DefaultSelector())
        for interface in [IPv4Interface('127.0.0.1/32'),*args.lan]:
            if not interface.ip.is_loopback and not any(interface.network.subnet_of(n) for n in ranges):
                parser.error('仅支持局域网私有地址和对应网段')
            server=stack.enter_context(LocalPreview((str(interface.ip),args.port),Preview))
            server.allowed=interface.network
            server.timeout=0
            selector.register(server,EVENT_READ)
            print(f'http://{interface.ip}:{args.port}/',flush=True)
        while monotonic()-last<14400:
            for key,_ in selector.select(timeout=30):
                key.fileobj.handle_request()
