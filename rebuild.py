"""在项目内无窗口重建街区模型和离线页面。"""
from pathlib import Path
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


if __name__ == '__main__':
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
