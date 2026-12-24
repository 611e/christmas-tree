# 粒子圣诞树

Python 生成一棵旋转的 3D 粒子圣诞树，带有树顶爱心、闪烁彩灯、星光、地面光环和飘雪。网页使用 Canvas 绘制，会根据屏幕大小调整构图。CSS、JavaScript 和粒子数据均内嵌在 `index.html` 中，浏览器可离线打开。

## 本地运行

在项目目录打开终端，使用已安装的 Python 3。项目仅使用 Python 标准库。

```powershell
python .\christmas_tree.py
```

如果终端找不到 `python`，可以改用本机解释器的完整路径，例如 `& 'D:\你的Python目录\python.exe' .\christmas_tree.py`。运行会在脚本所在目录生成或刷新 `index.html`。双击该文件即可预览。

在 `christmas_tree.py` 顶部可以修改标题、副标题、底部祝福语、树的渐变配色、彩灯与爱心颜色，以及各类粒子数量。脚本内的 `HTML_TEMPLATE` 包含动画逻辑，可调整树的旋转速度、彩灯闪烁和飘雪。每次修改后重新运行脚本，并一并提交更新后的 `index.html`。

## 批量生成朋友的个性化贺卡

打开 `generate_greeting.py`，在顶部的 `FRIENDS` 列表中编辑每位朋友的配置。新增朋友时复制一个现有字典（包括大括号和末尾逗号），修改下列字段即可。

| 设置 | 用途 |
| --- | --- |
| `filename` | 每位朋友的独立文件名，例如 `alice.html` |
| `title` | 主标题 |
| `subtitle` | 副标题 |
| `footer` | 底部祝福语 |
| `tree_bottom`、`tree_top` | 树底部与顶部的 RGB 渐变颜色 |
| `light_colors` | 彩灯 RGB 颜色列表 |
| `heart_color` | 树顶爱心 RGB 颜色 |

文件名使用小写英文字母、数字、连字符或下划线，以 `.html` 结尾，每组配置的文件名必须唯一。RGB 每个分量的范围为 0～255。

### 统一调整文字排版

`generate_greeting.py` 顶部、`FRIENDS` 列表上方提供所有个性化贺卡共用的字号设置。

| 设置 | 默认值 |
| --- | --- |
| `TITLE_FONT_SIZE` | `clamp(26px, 4vw, 44px)` |
| `SUBTITLE_FONT_SIZE` | `clamp(14px, 2vw, 20px)` |
| `FOOTER_FONT_SIZE` | `clamp(14px, 1.8vw, 18px)` |
| `SUBTITLE_LETTER_SPACING` | `0.06em` |
| `FOOTER_LETTER_SPACING` | `0.04em` |

字号随屏幕宽度缩放。较长的文字自动换行，在高度不足时可在文字区域内滚动。修改全局排版后，重新生成需要更新的贺卡即可应用新样式。

### 批量生成

直接运行脚本，会逐个生成尚未存在的贺卡，自动跳过已有同名网页。

```powershell
python .\generate_greeting.py
```

### 单独生成

传入某位朋友在 `FRIENDS` 中的文件名，只处理对应贺卡；已有同名文件会跳过。

```powershell
python .\generate_greeting.py djn.html
```

### 确认覆盖指定贺卡

修改已有朋友的配置后，如果确认更新该网页，同时指定文件名和 `--overwrite`。

```powershell
python .\generate_greeting.py djn.html --overwrite
```

### 确认批量覆盖全部贺卡

调整全局字号、字间距或多位朋友的配置后，可使用以下命令一次重新生成 `FRIENDS` 列表中的全部贺卡，包括覆盖已有同名网页及生成缺失的网页。

```powershell
python .\generate_greeting.py --overwrite-all
```

`friends/` 中未列入 `FRIENDS` 的历史贺卡仍会保留。所有生成的贺卡均可双击离线预览，公共版 `index.html` 继续由原来的 `christmas_tree.py` 独立维护。

### 部署个性化网页

本地预览确认后，将 `generate_greeting.py`、更新后的 `README.md` 和实际需要发布的 `friends/` 中的 HTML 文件提交到 GitHub 的 `main` 分支。现有 Pages 使用仓库根目录作为发布来源时，贺卡会沿用该目录结构发布。

例如，`friends/alice.html` 发布后的访问地址为 `https://611e.github.io/christmas-tree/friends/alice.html`，可将对应链接发送给朋友。公开仓库中的贺卡可被其他人访问，建议使用昵称及适合公开的祝福文字。[GitHub Pages 站点说明](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site)

## 用 GitHub Pages 发布

1. 在 GitHub 创建名为 `christmas-tree` 的仓库。使用 GitHub Free 时，选择公开仓库。私有仓库的 Pages 支持取决于套餐，发布站点的访问权限也需要单独确认。[GitHub Pages 发布来源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
2. 将 `christmas_tree.py`、`index.html`、`README.md` 和 `.gitignore` 上传到仓库 `main` 分支的根目录。原版 `merry_christmas_tree.html` 保留在本地，手动上传时无需选择它。
3. 在仓库的 **Settings → Pages** 中选择 **Deploy from a branch**，将发布来源设为 `main` 和 `/(root)`，然后保存。
4. 发布完成后，在 **Settings → Pages** 复制站点地址。普通项目站点的地址格式为 `https://<GitHub用户名>.github.io/christmas-tree/`。将链接发给微信好友前，先用手机在微信内打开一次，确认可访问并能播放动画。
