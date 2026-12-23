"""在项目内无窗口重建街区模型和离线页面。加 --shots 可生成文档截图，--check 复查室内和招牌。"""
from pathlib import Path
import argparse
import os
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '过程'
PREVIEW = ROOT / '预览'


def blender_exe():
    if os.getenv('BLENDER_EXE'):
        return os.environ['BLENDER_EXE']
    for folder in (Path.home() / 'AppData/Local/Programs', Path(os.getenv('ProgramFiles', '.'))):
        versions = sorted((folder / 'Blender Foundation').glob('Blender */blender.exe'), reverse=True)
        if versions:
            return next((p for p in versions if p.parent.name == 'Blender 5.2'), versions[0])
    exe = shutil.which('blender')
    if not exe:
        raise SystemExit('找不到 Blender。请设置环境变量 BLENDER_EXE 指向 blender.exe。')
    return exe


def screenshots():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel='chrome', headless=True, args=[
            '--enable-unsafe-swiftshader', '--use-angle=swiftshader',
            '--disable-background-networking', '--disable-gpu-shader-disk-cache'])
        page = browser.new_page(viewport={'width': 1180, 'height': 750})
        page.goto((ROOT / '街区漫游.html').as_uri()+'?view=2')
        page.wait_for_selector('#mark')
        for key, name in [('l', '地标'), ('b', '全桥'), ('6', '街巷'), ('4', '下城'), ('8', '子弟校'), ('1','中街'),
                          ('g','上城'), ('v','俯看中街'), ('3','天文馆'), ('4','机电设计院'),
                          ('5','登云邨'), ('v','圆天井'), ('6','收讯台'), ('v','上街梯'),
                          ('7','东山民航'), ('8','跳水馆'), ('v','跳台'), ('9','环翠邨'), ('v','楼顶街'), ('0','南岸客运'),
                          ('v','江岸路'), ('3',None), ('v','仰望北岭'), ('2',None), ('v','星海观景厅'),
                          ('4',None), ('v','星光旱冰场'), ('b',None), ('b','佛前桥'),
                          ('i','美都冰室'), ('v','冰室街口'), ('2','戏院门厅'), ('3','理发店'),
                          ('4','西岸客厅'), ('v','西岸窗外'), ('5','邮工宿舍'), ('v','邮工窗外'),
                          ('6','新华书店'), ('7','友谊百货'), ('8','电器行'), ('9','海燕冰室'),
                          ('0','旋转餐厅'), ('v','餐厅外观')]:
            if name=='街巷':
                page.keyboard.press('h')
                page.wait_for_timeout(2300)
            page.keyboard.press(key)
            page.evaluate('() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))')
            if name:
                page.screenshot(path=PREVIEW / (name + '.png'))
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='检查招牌遮挡和外部构件侵入室内的情况')
    parser.add_argument('--shots', action='store_true', help='额外导出全景、上城、街巷等预览图')
    args = parser.parse_args()
    for path in (CACHE, PREVIEW):
        path.mkdir(exist_ok=True)
    exe = blender_exe()
    os.environ.update(TEMP=str(CACHE), TMP=str(CACHE), PYTHONDONTWRITEBYTECODE='1')
    env = os.environ.copy()
    for key in ('HOME', 'USERPROFILE', 'XDG_CACHE_HOME'):
        env[key] = str(CACHE)
    for key in ('BLENDER_USER_RESOURCES', 'BLENDER_USER_CONFIG', 'BLENDER_USER_SCRIPTS',
                'BLENDER_USER_DATAFILES', 'BLENDER_USER_EXTENSIONS', 'BLENDER_USER_CACHE',
                'CUDA_CACHE_PATH', 'OPTIX_CACHE_PATH'):
        env[key] = str(CACHE / key)
    subprocess.run([exe, '-b', '--factory-startup', '--disable-autoexec', '-t', '8',
                    '--python-exit-code', '4', '-P', '脚本/build.py'],
                   cwd=ROOT, env=env, check=True)
    if args.check:
        subprocess.run([exe, '-b', '--factory-startup', '--disable-autoexec', '-t', '6',
                        '五点钟_街区布局.blend', '--python-exit-code', '5', '-P', '脚本/检查净空.py'],
                       cwd=ROOT, env=env, check=True)
    if args.shots:
        screenshots()
