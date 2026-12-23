"""离线打包，网页随附压缩后的真实几何。"""
from pathlib import Path
import base64
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def pack():
    data=base64.b64encode((ROOT/'过程'/'scene.gz').read_bytes()).decode('ascii')
    bounds=(ROOT/'过程'/'bounds.json').read_text('utf8')
    lamps=(ROOT/'过程'/'lamps.json').read_text('utf8')
    v=(ROOT/'过程'/'views.json').read_text('utf8')
    page=(HERE/'viewer.html').read_text('utf8')
    if not (ROOT/'核心区漫游.html').is_file():
        page=page.replace('<a id="core"', '<a hidden id="core"')
    page=page.replace('/*ENGINE*/',(HERE/'render.js').read_text('utf8')).replace('/*DATA*/',f"const VIEWS={v};const BOUNDS={bounds};const LAMPS={lamps};const MODEL='{data}';")
    path=ROOT/'街区漫游.html'
    path.write_text(page,'utf8')
    print(path.name, path.stat().st_size)
if __name__=='__main__':pack()
