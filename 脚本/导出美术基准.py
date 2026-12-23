"""在独立临时目录重建第四版，导出灰青午后对照页，不覆盖当前布局。"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html import escape
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs' / 'art-v1'
OUTPUT = ROOT / '预览' / '美术基准01'
SHOTS = '第四版粗模_精修预想'
# 固定底图对应的提交，避免后续调整布局时机位一起改变。
LAYOUT = '76e00425d006d0d544702c13cb95697a8a578e9c'


def capture(folder):
    archive = subprocess.check_output(
        ['git', 'archive', '--format=zip', LAYOUT, '脚本', 'rebuild.py'], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        files.extractall(folder)
    subprocess.run([sys.executable, '-B', '-X', 'utf8', 'rebuild.py'], cwd=folder, check=True)
    views = folder / '过程' / 'views.json'
    cameras = json.loads(views.read_text('utf-8'))
    if len(cameras) != 40 or cameras[5]['name'] != '穿楼地铁':
        raise ValueError('机位与第四版不一致')
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel='chrome', headless=True, args=[
            '--enable-unsafe-swiftshader', '--use-angle=swiftshader',
            '--disable-background-networking', '--disable-gpu-shader-disk-cache',
            '--disable-crash-reporter'])
        page = browser.new_page(viewport={'width': 1536, 'height': 1024})
        page.goto((folder / '街区漫游.html').as_uri() + '?view=6')
        page.locator('#views button[aria-pressed=true]', has_text='穿楼地铁').wait_for()
        page.keyboard.press('h')
        page.locator('#hud').wait_for(state='hidden')
        page.locator('#notice').wait_for(state='hidden')
        page.screenshot(path=folder / '底图.png')
        browser.close()
    return views


def render_page():
    def read(path):
        return (SOURCE / path).read_text('utf-8-sig')

    def prompt(name):
        return read(Path(SHOTS) / name).split('## 提示词', 1)[1].strip()

    # 模板中的每一轮先介绍输入图，空行之后是可直接复制的提示词。
    rounds = read('跨机位提示词.md').split('\n## ')[2:4]
    light, detail = [part.split('\n\n', 2)[2].strip() for part in rounds]
    parts = [
        ('01　原始提示词 · 灰青光色', '第四版原机位 + 工人电影院参考图', prompt('灰青午后_创作提示词.md')),
        ('02　原始提示词 · 细节确认稿', '灰青初稿 + 工人电影院参考图', prompt('灰青午后_细节版提示词.md')),
        ('03　跨机位模板 · 光色与材质', '新布局截图 + 灰青细节确认稿', light),
        ('04　跨机位模板 · 场景细化', '新机位第一轮选定图 + 灰青细节确认稿', detail),
    ]
    entries = ''.join(
        f'<details><summary>{title}</summary><p>{inputs}</p><pre>{escape(text)}</pre>'
        '<button>复制提示词</button></details>' for title, inputs, text in parts)
    return read('基准页面模板.html').replace('{{DETAILS}}', entries)


def main():
    cache = ROOT / '过程'
    cache.mkdir(exist_ok=True)
    os.environ.update(TEMP=str(cache), TMP=str(cache))
    html = render_page()
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        folder = Path(tmp)
        views = capture(folder)
        shutil.copytree(SOURCE, OUTPUT, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('基准页面模板.html'))
        shutil.copyfile(views, OUTPUT / 'layout-v4_机位快照.json')
        shutil.copyfile(folder / '底图.png', OUTPUT / SHOTS / '穿楼地铁_第四版原机位.png')
        (OUTPUT / '美术基准.html').write_text(html, encoding='utf-8')
    print('导出完成', OUTPUT / '美术基准.html')


if __name__ == '__main__':
    main()
