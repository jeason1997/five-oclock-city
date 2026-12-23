# 五点钟 · 初版街区

这里保存第一版的原始建模与网页脚本。首版制作时尚未建立 Git 仓库，本次从本地留档补录，并补上重建入口。

![初版全区鸟瞰](docs/first.png)

## 重建初版

在 Windows 上安装 Python 和 Blender，确保有黑体或微软雅黑。在项目根目录运行以下命令。

```powershell
python -B rebuild.py
```

脚本会在后台生成 `五点钟_街区布局.blend` 和 `街区漫游.html`。可用环境变量 `BLENDER_EXE` 指定 Blender 程序。打开网页后，用数字键 1 至 6 切换穿楼地铁、全区鸟瞰、医院后街、少年宫、工人影院和空中连廊。
