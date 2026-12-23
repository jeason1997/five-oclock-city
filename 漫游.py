"""打包《五点钟》两个离线三维页面。复用已有工程，缺少工程时按顺序生成。"""
import argparse
import base64
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
SCRIPTS=ROOT/'脚本'
CACHE=ROOT/'过程'
SOURCE=CACHE/'五点钟_核心区精修_桥街细部.blend'
SHOTS=('06','03','56','57','58','59')

def run(*args):
    subprocess.run([sys.executable,'-B',*args],cwd=ROOT,check=True)

def picture(n):
    return CACHE/f'街面精修_{n}.png'

def prepare(args):
    if not args.pack:
        if not (ROOT/'五点钟_街区布局.blend').is_file():
            run('rebuild.py')
        if not SOURCE.is_file():
            if not (ROOT/'五点钟_核心精模.blend').is_file():
                run('精模.py')
            run('精模.py','脚本/refine.py','--reuse','--streets','--grade','--smoke','--save')
        if args.stills:
            needed=[n for n in SHOTS if not picture(n).is_file() or picture(n).stat().st_mtime<SOURCE.stat().st_mtime]
            if needed:
                run('精模.py','脚本/refine.py','--reuse','--streets','--reopen',*(['--gpu'] if args.gpu else []),*needed)
        run('精模.py','脚本/core_export.py')
    if not (CACHE/'scene.gz').exists() and not (ROOT/'街区漫游.html').is_file():
        raise FileNotFoundError('缺少全城离线数据。请先另存手工修改的布局，再用 python -B rebuild.py 生成。')

def encoded(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')

def js(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')

def pack():
    meta=json.loads((CACHE/'精修漫游.json').read_text('utf8'))
    if (CACHE/'精修漫游.json').stat().st_mtime < SOURCE.stat().st_mtime:
        raise ValueError('精修工程已变化，请去掉 --pack 重新提取网格。')
    views=meta.pop('views')
    bounds=meta.pop('bounds')
    stills={int(n):'data:image/png;base64,'+encoded(picture(n)) for n in SHOTS
            if picture(n).is_file() and picture(n).stat().st_mtime>=SOURCE.stat().st_mtime}
    engine='\n'.join((SCRIPTS/name).read_text('utf-8-sig') for name in ('core_mesh.js','core_plume.js','render.js'))
    page=(SCRIPTS/'core_viewer.html').read_text('utf-8-sig').replace('/*ENGINE*/',engine)
    prefix,suffix=page.split('/*DATA*/')
    # 二进制数据逐段写入，避免在内存里同时拼接多个含中文的长字符串。
    temp=CACHE/'精修网页.tmp'
    with temp.open('w',encoding='utf8',newline='\n') as out:
        out.write(prefix)
        out.write(f'const CORE={js(meta)},VIEWS={js(views)},BOUNDS={js(bounds)},LAMPS=[];\n')
        out.write('const STILLS='+js(stills)+';\n')
        for key,path in [('MODEL','精修顶点.gz'),('INDICES','精修索引.gz')]:
            out.write('const '+key+"='")
            out.write(encoded(CACHE/path))
            out.write("';\n")
        out.write(suffix)
    target=ROOT/'核心区漫游.html'
    temp.replace(target)
    if all((CACHE/f).is_file() for f in ('scene.gz','views.json','lamps.json','bounds.json')):
        run('脚本/pack.py')
    print(target.name,len(views),'机位',len(stills),'张实渲',round(target.stat().st_size/1048576,1),'MiB')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--pack',action='store_true',help='仅更新页面模板，沿用已有几何缓存')
    modes.add_argument('--stills',action='store_true',help='补渲缺失或早于桥街工程的六个 Cycles 画面')
    parser.add_argument('--gpu',action='store_true',help='补渲时优先使用 OptiX')
    opts=parser.parse_args()
    prepare(opts)
    pack()
