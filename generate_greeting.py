"""生成独立的个性化圣诞树贺卡，复用公共版的粒子和动画。"""

import argparse
import html
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch

import christmas_tree as tree


# ======================== 个性化设置 ========================

# 所有个性化贺卡共用的文字排版（最小字号、随屏幕缩放、最大字号）。
TITLE_FONT_SIZE = "clamp(26px, 4vw, 44px)"  # 主标题字号
SUBTITLE_FONT_SIZE = "clamp(14px, 2vw, 20px)"  # 副标题字号
FOOTER_FONT_SIZE = "clamp(14px, 1.8vw, 18px)"  # 底部祝福语字号
SUBTITLE_LETTER_SPACING = "0.06em"  # 副标题字间距
FOOTER_LETTER_SPACING = "0.04em"  # 底部祝福语字间距

# 每个字典代表一位朋友。新增朋友时，复制完整的 { ... } 配置，
# 修改文字、颜色与文件名（文件名必须唯一）。RGB 每个数字为 0～255。
FRIENDS = [
    # 杜佳宁
    {
        "filename": "djn.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 小度",  # 副标题
        "footer": "祝我们杜老板早日买房呀！",  # 底部祝福语
        "tree_bottom": (45, 155, 130),
                "tree_top": (185, 250, 220),
                "light_colors": [
                    (130, 240, 210),
                     (205, 255, 235),
                    (170, 220, 255),
                    (245, 255, 245),
                ],
                "heart_color": (190, 255, 225),
    },
    # 陈亨琦
    {
        "filename": "penguin.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 企鹅公主",  # 副标题
        "footer": "早日成为特别厉害的大医生！",  # 底部祝福语
        "tree_bottom": (90, 125, 180),
                "tree_top": (225, 240, 255),
                "light_colors": [
                    (165, 200, 255),
                    (215, 235, 255),
                    (200, 190, 240),
                    (250, 250, 255),
                ],
                "heart_color": (220, 230, 255),
    },
    # 黄琬婷
    {
        "filename": "cherry.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 好问题",  # 副标题
        "footer": "你一定会变成特别棒的人哒！",  # 底部祝福语
        "tree_bottom": (90, 125, 180),
                "tree_top": (225, 240, 255),
                "light_colors": [
                    (165, 200, 255),
                    (215, 235, 255),
                    (200, 190, 240),
                    (250, 250, 255),
                ],
                "heart_color": (220, 230, 255),
    },
    # 徐颢
    {
        "filename": "xh.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 耗子",  # 副标题
        "footer": "多多和段艺璇见面呀！",  # 底部祝福语
        "tree_bottom": (105, 75, 205),
                "tree_top": (220, 195, 255),
                "light_colors": [
                    (190, 150, 255),
                    (255, 175, 225),
                    (155, 190, 255),
                    (240, 225, 255),
                ],
                "heart_color": (235, 170, 255),
    },
    # 张姝彦
    {
        "filename": "zsy.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 樟树岩",  # 副标题
         "footer": "天天开心!多吃牛脆脆呀!",  # 底部祝福语
        "tree_bottom": (180, 130, 85),
                "tree_top": (255, 229, 190),
                "light_colors": [
                    (255, 205, 145),
                    (245, 170, 190),
                    (255, 230, 210),
                    (255, 245, 225),
                ],
                "heart_color": (255, 185, 205),
    },
    # 李曼琦
    {
        "filename": "lmq.html",  # 输出文件名
        "title": "Merry Christmas!Happy Birthday!",  # 主标题
        "subtitle": "圣诞快乐 两毛钱 生日快乐",  # 副标题
         "footer": "永远开心!永远健康!永远幸福!",  # 底部祝福语
        "tree_bottom": (180, 130, 85),
                "tree_top": (255, 229, 190),
                "light_colors": [
                    (255, 205, 145),
                    (245, 170, 190),
                    (255, 230, 210),
                    (255, 245, 225),
                ],
                "heart_color": (255, 185, 205),
    },    
    # 蔡京恩
    {
        "filename": "cgd.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 蔡咕咚",  # 副标题
         "footer": "天天开心呀小宝宝!考试加油!",  # 底部祝福语
        "tree_bottom": (55, 150, 235),
                "tree_top": (195, 235, 255),
                "light_colors": [
                    (255, 175, 220),
                    (255, 210, 235),
                    (155, 215, 255),
                    (235, 245, 255),
                ],
                "heart_color": (255, 170, 215),
    },
    # 蔡京恩2
    {
        "filename": "cjjrs.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 蔡京酱肉丝",  # 副标题
         "footer": "吃很多好吃的!玩很多好玩的!随时走你!",  # 底部祝福语
        "tree_bottom": (40, 160, 170),
                "tree_top": (195, 180, 255),
                "light_colors": [
                    (100, 240, 210),
                    (140, 210, 255),
                    (210, 165, 255),
                    (235, 225, 255),
            ],
            "heart_color": (210, 170, 255),
    },    
    # 陶彦蓓
    {
        "filename": "koa.html",  # 输出文件名
        "title": "Merry Christmas!",  # 主标题
        "subtitle": "圣诞快乐 踢歪被",  # 副标题
         "footer": "我们一定会过上我们想象中的未来的!去草原!去海边!去冰岛!去雪山!去看动物迁徙!去看潮起潮落!去看极光!去看世界!",  # 底部祝福语
        "tree_bottom": (180, 130, 85),
                "tree_top": (255, 229, 190),
                "light_colors": [
                    (255, 205, 145),
                    (245, 170, 190),
                    (255, 230, 210),
                    (255, 245, 225),
            ],
            "heart_color": (255, 185, 205),
    },    
]

# ============================================================

FRIENDS_DIR = Path(__file__).resolve().parent / "friends"
PAGES_BASE_URL = "https://611e.github.io/christmas-tree/friends/"


def validate_filename(filename):
    if not isinstance(filename, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*\.html", filename):
        raise ValueError("文件名须由小写英文字母、数字、连字符或下划线组成，并以 .html 结尾。")
    if re.fullmatch(r"con|prn|aux|nul|com[1-9]|lpt[1-9]", Path(filename).stem):
        raise ValueError("文件名是 Windows 保留名称，请改用其他名称。")


def validate_color(name, color):
    if (
        not isinstance(color, (tuple, list))
        or len(color) != 3
        or any(type(channel) is not int or not 0 <= channel <= 255 for channel in color)
    ):
        raise ValueError(f"{name} 必须是三个 0～255 的整数，例如 (255, 170, 215)。")


def generate_html(friend):
    for key in ("title", "subtitle", "footer"):
        if not isinstance(friend[key], str):
            raise ValueError(f"{key} 必须是文字字符串。")
    for key in ("tree_bottom", "tree_top", "heart_color"):
        validate_color(key, friend[key])
    light_colors = friend["light_colors"]
    if not isinstance(light_colors, (list, tuple)) or not light_colors:
        raise ValueError("light_colors 至少需要一种 RGB 颜色。")
    for color in light_colors:
        validate_color("light_colors", color)

    # 临时使用贺卡配色，复用原生成函数，生成后恢复公共版模块的设置。
    with patch.multiple(
        tree,
        TREE_COLOR_BOTTOM=friend["tree_bottom"],
        TREE_COLOR_TOP=friend["tree_top"],
        LIGHT_COLORS=light_colors,
        HEART_COLOR=friend["heart_color"],
    ):
        scene = {
            "tree": tree.gen_tree_points(),
            "ground": tree.gen_ground_points(),
            "stars": tree.gen_star_points(),
            "heart": tree.gen_heart_points(),
            "lights": tree.gen_lights(),
        }

    # 在个性化网页中覆盖文字样式，公共版模板仍由原模块维护。
    # 极长文字可在各自区域滚动，为原有的树身自适应算法预留空间。
    template = tree.HTML_TEMPLATE.replace("</style>", f"""
html {{
    -webkit-text-size-adjust: 100%;
    text-size-adjust: 100%;
}}
.greeting, .footer {{
    overflow-y: auto;
    pointer-events: auto;
}}
.greeting {{ max-height: 32vh; }}
.footer {{ max-height: 30vh; }}
.greeting h1, .greeting p, .footer {{
    overflow-wrap: anywhere;
    word-break: normal;
    white-space: pre-line;
}}
.greeting h1 {{
    font-size: {TITLE_FONT_SIZE};
    line-height: 1.25;
}}
.greeting p {{
    font-size: {SUBTITLE_FONT_SIZE};
    letter-spacing: {SUBTITLE_LETTER_SPACING};
    line-height: 1.4;
}}
.footer {{
    font-size: {FOOTER_FONT_SIZE};
    letter-spacing: {FOOTER_LETTER_SPACING};
    line-height: 1.55;
}}
</style>""", 1)

    # 让树顶光晕随爱心颜色变化，沿用原模板的透明度和亮度差。
    for original, offsets, opacity in (
        ("rgba(255,130,185,.23)", (0, 40, 30), ".23"),
        ("rgba(255,100,170,0)", (0, 70, 45), "0"),
    ):
        rgb = ",".join(str(max(0, c - offset)) for c, offset in zip(friend["heart_color"], offsets))
        template = template.replace(original, f"rgba({rgb},{opacity})")

    replacements = {
        "__PAGE_TITLE__": html.escape(friend["title"]),
        "__SUBTITLE__": html.escape(friend["subtitle"]),
        "__FOOTER_TEXT__": html.escape(friend["footer"]),
        "__SCENE_DATA__": json.dumps(scene, ensure_ascii=False, separators=(",", ":")),
    }
    # 单次替换可以保留祝福文字中的特殊字符与类似占位符的纯文本。
    return re.sub(r"__(?:PAGE_TITLE|SUBTITLE|FOOTER_TEXT|SCENE_DATA)__",
                  lambda match: replacements[match.group()], template)


def write_greeting(output_path, page, overwrite):
    if not overwrite:
        # 独占创建，即使同时运行两次，也不会覆盖同名文件。
        with output_path.open("x", encoding="utf-8") as file:
            file.write(page)
        return

    # 明确允许覆盖时，先完整写入临时文件，再替换目标，避免半成品。
    temporary = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=output_path.parent, delete=False
    )
    temporary_path = Path(temporary.name)
    try:
        with temporary:
            temporary.write(page)
        temporary_path.replace(output_path)
    finally:
        temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="批量生成朋友的个性化圣诞树网页。")
    parser.add_argument("filename", nargs="?",
                        help="仅生成 FRIENDS 中指定文件名的贺卡，例如 alice.html。")
    overwrite_options = parser.add_mutually_exclusive_group()
    overwrite_options.add_argument("--overwrite", action="store_true",
                                  help="明确确认替换指定文件名的已有贺卡，必须同时提供文件名。")
    overwrite_options.add_argument("--overwrite-all", action="store_true",
                                  help="重新生成 FRIENDS 中的全部贺卡，覆盖已有同名文件。")
    args = parser.parse_args()

    if args.overwrite and not args.filename:
        parser.error("--overwrite 必须同时指定一个文件名。")
    if args.overwrite_all and args.filename:
        parser.error("--overwrite-all 不需要指定文件名。")
    overwrite = args.overwrite or args.overwrite_all

    try:
        friends_by_filename = {}
        for friend in FRIENDS:
            filename = friend["filename"]
            validate_filename(filename)
            if filename in friends_by_filename:
                raise ValueError(f"FRIENDS 中存在重复文件名：{filename}")
            friends_by_filename[filename] = friend

        if args.filename:
            validate_filename(args.filename)
            if args.filename not in friends_by_filename:
                raise ValueError(f"FRIENDS 中找不到文件名：{args.filename}")
            selected = [friends_by_filename[args.filename]]
        else:
            selected = FRIENDS
        FRIENDS_DIR.mkdir(exist_ok=True)
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"配置错误：{error}\n")

    generated = 0
    skipped = 0
    for friend in selected:
        filename = friend["filename"]
        output_path = FRIENDS_DIR / filename
        if not overwrite and (output_path.exists() or output_path.is_symlink()):
            print(f"跳过已有网页：{filename}")
            skipped += 1
            continue
        try:
            page = generate_html(friend)
            write_greeting(output_path, page, overwrite)
        except FileExistsError:
            # 另一个进程可能刚刚生成同名网页，独占写入仍会保护原文件。
            if overwrite:
                parser.exit(1, f"覆盖失败：{filename}\n")
            print(f"跳过已有网页：{filename}")
            skipped += 1
            continue
        except (KeyError, TypeError, ValueError, OSError) as error:
            parser.exit(1, f"生成 {filename} 失败：{error}\n")

        print(f"贺卡生成成功：{output_path}")
        print(f"部署后的访问网址：{PAGES_BASE_URL}{filename}")
        generated += 1

    print(f"处理完成：生成 {generated} 个，跳过 {skipped} 个。")


if __name__ == "__main__":
    main()
