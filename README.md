# 粒子圣诞树

Python 生成一棵旋转的 3D 粒子圣诞树，带有树顶爱心、闪烁彩灯、星光、地面光环和飘雪。网页使用 Canvas 绘制，会根据屏幕大小调整构图。CSS、JavaScript 和粒子数据均内嵌在 `index.html` 中，浏览器可离线打开。

## 本地运行

在项目目录打开终端，使用已安装的 Python 3。项目仅使用 Python 标准库。

```powershell
python .\christmas_tree.py
```

如果终端找不到 `python`，可以改用本机解释器的完整路径，例如 `& 'D:\你的Python目录\python.exe' .\christmas_tree.py`。运行会在脚本所在目录生成或刷新 `index.html`。双击该文件即可预览。

在 `christmas_tree.py` 顶部可以修改标题、副标题、底部祝福语、树的渐变配色、彩灯与爱心颜色，以及各类粒子数量。脚本内的 `HTML_TEMPLATE` 包含动画逻辑，可调整树的旋转速度、彩灯闪烁和飘雪。每次修改后重新运行脚本，并一并提交更新后的 `index.html`。

## 用 GitHub Pages 发布

1. 在 GitHub 创建名为 `christmas-tree` 的仓库。使用 GitHub Free 时，选择公开仓库。私有仓库的 Pages 支持取决于套餐，发布站点的访问权限也需要单独确认。[GitHub Pages 发布来源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
2. 将 `christmas_tree.py`、`index.html`、`README.md` 和 `.gitignore` 上传到仓库 `main` 分支的根目录。原版 `merry_christmas_tree.html` 保留在本地，手动上传时无需选择它。
3. 在仓库的 **Settings → Pages** 中选择 **Deploy from a branch**，将发布来源设为 `main` 和 `/(root)`，然后保存。
4. 发布完成后，在 **Settings → Pages** 复制站点地址。普通项目站点的地址格式为 `https://<GitHub用户名>.github.io/christmas-tree/`。将链接发给微信好友前，先用手机在微信内打开一次，确认可访问并能播放动画。
