"""用本机 Blender 后台生成精模。无参数建模，附加机位编号可直接试渲。"""
import os, subprocess,sys
from pathlib import Path
from rebuild import blender_exe

root=Path(__file__).resolve().parent
cache=root/'过程'
cache.mkdir(exist_ok=True)
(root/'预览').mkdir(exist_ok=True)
exe=blender_exe()
env=os.environ.copy()
for k in ('TEMP','TMP','HOME','USERPROFILE','XDG_CACHE_HOME','LOCALAPPDATA','APPDATA'):
    env[k]=str(cache)
for k in ('BLENDER_USER_RESOURCES','BLENDER_USER_CONFIG','BLENDER_USER_SCRIPTS',
          'BLENDER_USER_DATAFILES','BLENDER_USER_EXTENSIONS','BLENDER_USER_CACHE',
          'CUDA_CACHE_PATH','OPTIX_CACHE_PATH'):
    env[k]=str(cache/k)
env.update(PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1')
args=sys.argv[1:]
script=args.pop(0) if args and args[0].endswith('.py') else '脚本/fine_scene.py'
cmd=[exe,'-b','--factory-startup','--disable-autoexec','-t',os.getenv('FINE_THREADS','12')]
if '--reuse' in args:
    cmd+=['五点钟_核心精模.blend']
sys.exit(subprocess.call(cmd+['--python-exit-code','4','-P',script,'--']+args,cwd=root,env=env))
