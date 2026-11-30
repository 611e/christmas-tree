"""
Merry Christmas - Python 生成独立 HTML 圣诞树
运行：python christmas_tree.py
输出：同目录下的 index.html

不需要 pygame 或其他第三方库。
Python 生成 3D 粒子数据，HTML/JavaScript Canvas 负责自动动画。
"""

import html
import json
import math
import random
from pathlib import Path


# ============================================================
#                         可修改设置
# ============================================================

# ① 网页文字：直接修改下面三个字符串
PAGE_TITLE = "Merry Christmas"
SUBTITLE = "A LITTLE SPARKLE FOR YOUR WINTER NIGHT"
FOOTER_TEXT = "WISHING YOU A PEACEFUL AND MAGICAL HOLIDAY"

# ② 圣诞树颜色：RGB 格式，每个数字范围为 0~255
# TREE_COLOR_BOTTOM = 树底部颜色；TREE_COLOR_TOP = 树顶部颜色
TREE_COLOR_BOTTOM = (55, 165, 155)
TREE_COLOR_TOP = (165, 235, 255)
TREE_COLOR_VARIATION = 10  # 颜色随机变化幅度

# ③ 彩灯颜色
LIGHT_COLORS = [
    (255, 205, 115),   # 金色
    (255, 105, 135),   # 粉红
    (115, 220, 255),   # 冰蓝
    (255, 245, 215),   # 暖白
]

# ④ 树顶爱心颜色
HEART_COLOR = (255, 125, 180)

# ⑤ 粒子数量：数量越多越细腻，也越考验浏览器性能
TREE_HEIGHT = 11.5
TREE_POINTS = 28000
GROUND_POINTS = 3200
STAR_POINTS = 850
HEART_POINTS = 1000
LIGHT_POINTS = 260

TAU = math.tau


# ============================================================
#                       基础颜色工具
# ============================================================

def clamp_color(value):
    return max(0, min(255, int(value)))


def tree_color(h):
    """按高度在树底色与树顶色之间渐变。h=0 为底部，h=1 为顶部。"""
    blend = 0.18 + 0.82 * h
    color = []

    for bottom, top in zip(TREE_COLOR_BOTTOM, TREE_COLOR_TOP):
        value = bottom * (1 - blend) + top * blend
        value += random.randint(
            -TREE_COLOR_VARIATION,
            TREE_COLOR_VARIATION
        )
        color.append(clamp_color(value))

    return tuple(color)


# ============================================================
#                    生成 3D 圣诞树主体粒子
# ============================================================

def gen_tree_points():
    """螺旋树枝 + 内部填充，构成饱满的圣诞树点云。"""
    points = []
    spiral_n = int(TREE_POINTS * 0.68)
    loops = 9

    # 约 68% 的点沿螺旋树枝分布
    for _ in range(spiral_n):
        u = random.random()
        h = 1.0 - u
        y = TREE_HEIGHT * h + 0.18

        base_r = (1.0 - h) ** 1.1 * 3.2
        branch_wave = max(
            0.0, math.sin((h * 5.8 + 0.15) * TAU)
        )
        base_r *= 1.0 + 0.65 * branch_wave

        angle = u * loops * TAU + random.uniform(-0.22, 0.22)
        radius = base_r * random.uniform(0.85, 1.08)

        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        points.append([
            x, y, z, *tree_color(h), random.uniform(0.65, 1.45)
        ])

    # 其余点填充树冠内部
    fill_n = TREE_POINTS - spiral_n

    for _ in range(fill_n):
        h = random.random() ** 1.9
        y = TREE_HEIGHT * h + 0.2 + random.uniform(-0.08, 0.08)

        base_r = (1.0 - h) ** 1.1 * 4.3
        branch_wave = max(
            0.0, math.sin((h * 5.8 + 0.15) * TAU)
        )
        base_r *= 1.0 + 0.65 * branch_wave

        radius = base_r * math.sqrt(random.random())
        angle = random.random() * TAU
        x = math.cos(angle) * radius + random.uniform(-0.08, 0.08)
        z = math.sin(angle) * radius + random.uniform(-0.08, 0.08)

        points.append([
            x, y, z, *tree_color(h), random.uniform(0.55, 1.2)
        ])

    return points


# ============================================================
#                       地面环形光点
# ============================================================

def gen_ground_points():
    points = []
    rings = [4.6, 6.0, 7.4, 8.8, 10.2, 11.4]
    colors = [
        (115, 190, 255),
        (160, 220, 255),
        (205, 238, 255),
        (100, 155, 230),
    ]

    for _ in range(GROUND_POINTS):
        ring = random.choice(rings)
        angle = random.random() * TAU
        radius = ring + random.uniform(-0.13, 0.13)

        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        y = -0.22 + random.uniform(-0.04, 0.04)
        color = random.choice(colors)

        points.append([
            x, y, z, *color, random.uniform(0.6, 1.5)
        ])

    return points


# ============================================================
#                         背景星光
# ============================================================

def gen_star_points():
    points = []

    for _ in range(STAR_POINTS):
        x = random.uniform(-17, 17)
        y = random.uniform(-2, 17)
        z = random.uniform(-17, 17)
        brightness = random.randint(150, 255)

        color = (
            (150, 205, 255)
            if random.random() < 0.3
            else (brightness - 15, brightness, 255)
        )

        points.append([
            x, y, z, *color,
            random.uniform(0.45, 1.5),
            random.uniform(0, TAU)
        ])

    return points


# ============================================================
#                         树顶 3D 爱心
# ============================================================

def gen_heart_points():
    points = []
    top_y = TREE_HEIGHT + 0.12
    scale = 0.9

    while len(points) < HEART_POINTS:
        x = random.uniform(-1.3, 1.3)
        y = random.uniform(-1.4, 1.4)

        # 心形隐式方程
        f = (x * x + y * y - 1.0) ** 3 - x * x * (y ** 3)

        if f <= 0:
            wx = x * scale * 0.8
            wy = top_y + (y + 1.0) * scale * 0.5
            wz = random.uniform(-0.18, 0.18)

            glow = max(0.0, 1.0 - math.hypot(x, y) / 1.8)
            color = tuple(
                clamp_color(c + (1.0 - c / 255) * 35 * glow)
                for c in HEART_COLOR
            )

            points.append([
                wx, wy, wz, *color, random.uniform(0.8, 1.7)
            ])

    return points


# ============================================================
#                         树上的彩灯
# ============================================================

def gen_lights():
    lights = []

    for _ in range(LIGHT_POINTS):
        h = random.uniform(0.08, 0.96)
        branch_wave = max(
            0.0, math.sin((h * 5.8 + 0.15) * TAU)
        )

        radius_max = (1.0 - h) ** 1.1 * 3.2
        radius_max *= 1.0 + 0.65 * branch_wave

        angle = random.random() * TAU
        radius = radius_max * random.uniform(0.78, 1.02)

        x = math.cos(angle) * radius
        z = math.sin(angle) * radius
        y = TREE_HEIGHT * h + 0.2

        color = random.choice(LIGHT_COLORS)
        phase = random.uniform(0, TAU)
        lights.append([x, y, z, *color, phase])

    return lights


# ============================================================
#                    HTML 网页模板（Canvas 动画）
# ============================================================

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#030817">
<title>__PAGE_TITLE__</title>
<style>
* { box-sizing: border-box; }
html, body {
    width: 100%; height: 100%; margin: 0; overflow: hidden;
    background: #030817;
}
body {
    color: #f2f7ff;
    font-family: Georgia, "Times New Roman", serif;
}
canvas {
    position: fixed; inset: 0; width: 100%; height: 100%;
    display: block;
}
.vignette {
    position: fixed; inset: 0; pointer-events: none;
    background: radial-gradient(
        ellipse at 50% 48%, transparent 25%, rgba(2, 6, 18, .30) 100%
    );
}
.greeting {
    position: fixed; top: clamp(24px, 5.5vh, 58px);
    left: 0; width: 100%; text-align: center;
    padding: 0 16px; pointer-events: none;
    text-shadow: 0 0 24px rgba(130, 195, 255, .28);
}
.greeting h1 {
    margin: 0; font-size: clamp(28px, 5vw, 54px);
    font-weight: 400; letter-spacing: .045em; color: #f2f7ff;
}
.greeting p {
    margin: 10px 0 0; font-family: Arial, sans-serif;
    font-size: clamp(10px, 1.5vw, 14px);
    letter-spacing: .22em; color: rgba(190, 220, 255, .76);
}
.footer {
    position: fixed; left: 0; right: 0;
    bottom: clamp(18px, 4vh, 38px);
    text-align: center; padding: 0 14px; pointer-events: none;
    color: rgba(190, 218, 250, .68);
    font: 11px/1.7 Arial, sans-serif; letter-spacing: .18em;
}
</style>
</head>
<body>
<canvas id="scene"></canvas>
<div class="vignette"></div>

<header class="greeting">
    <h1>__PAGE_TITLE__</h1>
    <p>__SUBTITLE__</p>
</header>
<div class="footer">__FOOTER_TEXT__</div>

<script>
"use strict";
const SCENE = __SCENE_DATA__;

(() => {
    const canvas = document.getElementById("scene");
    const ctx = canvas.getContext("2d", { alpha: false });
    const greeting = document.querySelector(".greeting");
    const footer = document.querySelector(".footer");
    const TAU = Math.PI * 2;
    const CAMERA = 20;
    const TREE_CENTER_Y = 5.8;
    const pitchCos = Math.cos(-0.18);
    const pitchSin = Math.sin(-0.18);

    let W = 0, H = 0, DPR = 1, focal = 600, backgroundFocal = 600;
    let sceneCenterY = 0, backgroundCenterY = 0;
    let angle = 0, lastFrame = 0;

    const reducedMotion = window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const rand = (a, b) => a + Math.random() * (b - a);

    // 单位焦距下，树身与爱心旋转一周的纵向投影范围。
    function getTreeBounds() {
        let top = 0, bottom = 0;
        for (const points of [SCENE.tree, SCENE.heart]) {
            for (const [x, y, z] of points) {
                const radius = Math.hypot(x, z);
                // 纵向投影随旋转后的 z 单调变化，只需检查两端。
                for (const depthOffset of [-radius, radius]) {
                    const depth = y * pitchSin + depthOffset * pitchCos + CAMERA;
                    const offset = (TREE_CENTER_Y - y * pitchCos +
                                    depthOffset * pitchSin) / depth;
                    top = Math.min(top, offset);
                    bottom = Math.max(bottom, offset);
                }
            }
        }
        return { top, bottom };
    }
    const treeBounds = getTreeBounds();

    function resize() {
        W = window.innerWidth;
        H = window.innerHeight;
        DPR = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.round(W * DPR);
        canvas.height = Math.round(H * DPR);
        ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
        backgroundFocal = Math.min(W, H) * 1.16;
        backgroundCenterY = H * 0.565;

        const top = greeting.getBoundingClientRect().bottom + 8;
        const bottom = footer.getBoundingClientRect().top - 8;
        const availableHeight = Math.max(1, bottom - top);
        const span = treeBounds.bottom - treeBounds.top;
        focal = span > 0 ? Math.min(backgroundFocal, availableHeight / span) :
                          backgroundFocal;
        const minCenter = top - treeBounds.top * focal;
        const maxCenter = top + availableHeight - treeBounds.bottom * focal;
        sceneCenterY = Math.max(minCenter, Math.min(backgroundCenterY, maxCenter));
    }
    window.addEventListener("resize", resize, { passive: true });
    resize();

    const snow = Array.from({ length: 82 }, () => ({
        x: rand(0, W), y: rand(0, H), r: rand(0.8, 2.5),
        speed: rand(22, 72), drift: rand(-12, 12), phase: rand(0, TAU)
    }));

    function project(p, rotation, camera = CAMERA, focalLength = focal,
                     centerY = sceneCenterY) {
        const x0 = p[0], y0 = p[1], z0 = p[2];
        const ca = Math.cos(rotation), sa = Math.sin(rotation);
        const x = x0 * ca - z0 * sa;
        const z = x0 * sa + z0 * ca;

        const y = y0 * pitchCos - z * pitchSin;
        const depthZ = y0 * pitchSin + z * pitchCos + camera;
        if (depthZ <= 0.4) return null;

        const scale = focalLength / depthZ;
        return {
            x: W * 0.5 + x * scale,
            y: centerY - (y - TREE_CENTER_Y) * scale,
            scale: scale
        };
    }

    function drawPointSet(points, rotation, alpha = 1) {
        for (const p of points) {
            const q = project(p, rotation);
            if (!q || q.x < -4 || q.x > W + 4 ||
                q.y < -4 || q.y > H + 4) continue;

            const size = Math.max(0.55, Math.min(2, p[6] * q.scale / 32));
            ctx.globalAlpha = alpha;
            ctx.fillStyle = `rgb(${p[3]},${p[4]},${p[5]})`;
            ctx.fillRect(q.x, q.y, size, size);
        }
        ctx.globalAlpha = 1;
    }

    function drawStars(time) {
        for (const p of SCENE.stars) {
            const q = project(p, angle * 0.08, 27, backgroundFocal, backgroundCenterY);
            if (!q || q.x < 0 || q.x > W || q.y < 0 || q.y > H) continue;

            ctx.globalAlpha = 0.35 + 0.45 * Math.sin(time * 0.001 + p[7]);
            ctx.fillStyle = `rgb(${p[3]},${p[4]},${p[5]})`;
            ctx.fillRect(q.x, q.y, p[6], p[6]);
        }
        ctx.globalAlpha = 1;
    }

    function drawLights(time) {
        for (const p of SCENE.lights) {
            const q = project(p, angle);
            if (!q || q.x < -20 || q.x > W + 20 ||
                q.y < -20 || q.y > H + 20) continue;

            const pulse = 0.72 + 0.28 * Math.sin(time * 0.0018 + p[6]);
            const radius = Math.max(1.5, Math.min(4.4, 3 * q.scale / 32)) * pulse;
            const color = `rgb(${p[3]},${p[4]},${p[5]})`;

            ctx.globalAlpha = 0.17 * pulse;
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.arc(q.x, q.y, radius * 4.2, 0, TAU);
            ctx.fill();

            ctx.globalAlpha = 0.95;
            ctx.beginPath();
            ctx.arc(q.x, q.y, radius, 0, TAU);
            ctx.fill();

            ctx.globalAlpha = 0.9;
            ctx.fillStyle = "#fff9e9";
            ctx.beginPath();
            ctx.arc(q.x - radius * 0.22, q.y - radius * 0.22,
                    Math.max(0.6, radius * 0.34), 0, TAU);
            ctx.fill();
        }
        ctx.globalAlpha = 1;
    }

    function drawHeartGlow() {
        const q = project([0, 12.35, 0], angle);
        if (!q) return;

        const radius = Math.max(18, Math.min(70, q.scale * 0.27));
        const gradient = ctx.createRadialGradient(q.x, q.y, 1, q.x, q.y, radius);
        gradient.addColorStop(0, "rgba(255,130,185,.23)");
        gradient.addColorStop(1, "rgba(255,100,170,0)");
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(q.x, q.y, radius, 0, TAU);
        ctx.fill();
    }

    function drawGroundGlow() {
        const x = W / 2;
        const y = sceneCenterY + H * (0.86 - 0.565) * focal / backgroundFocal;
        const radius = Math.min(W * 0.38, H * 0.24);
        const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
        gradient.addColorStop(0, "rgba(80,155,255,.13)");
        gradient.addColorStop(1, "rgba(35,95,180,0)");
        ctx.fillStyle = gradient;
        ctx.fillRect(x - radius, y - radius * 0.45, radius * 2, radius);
    }

    function drawSnow(dt, time) {
        for (const flake of snow) {
            if (!reducedMotion) {
                flake.y += flake.speed * dt;
                flake.x += (flake.drift +
                    Math.sin(time * 0.0008 + flake.phase) * 10) * dt;
            }

            if (flake.y > H + 5) {
                flake.y = -5;
                flake.x = rand(0, W);
            }
            if (flake.x < -5) flake.x = W + 5;
            if (flake.x > W + 5) flake.x = -5;

            ctx.globalAlpha = 0.45 + 0.35 * Math.sin(time * 0.001 + flake.phase);
            ctx.fillStyle = "#e4f4ff";
            ctx.beginPath();
            ctx.arc(flake.x, flake.y, flake.r, 0, TAU);
            ctx.fill();
        }
        ctx.globalAlpha = 1;
    }

    function drawBackground() {
        const bg = ctx.createLinearGradient(0, 0, 0, H);
        bg.addColorStop(0, "#030817");
        bg.addColorStop(0.55, "#08152b");
        bg.addColorStop(1, "#0a1830");
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);

        const halo = ctx.createRadialGradient(
            W / 2, H * 0.58, 0,
            W / 2, H * 0.58, Math.min(W, H) * 0.55
        );
        halo.addColorStop(0, "rgba(38,94,155,.18)");
        halo.addColorStop(1, "rgba(3,8,22,0)");
        ctx.fillStyle = halo;
        ctx.fillRect(0, 0, W, H);
    }

    function drawVignette() {
        const gradient = ctx.createRadialGradient(
            W / 2, H / 2, Math.min(W, H) * 0.22,
            W / 2, H / 2, Math.max(W, H) * 0.72
        );
        gradient.addColorStop(0, "rgba(0,0,0,0)");
        gradient.addColorStop(1, "rgba(0,0,8,.34)");
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, W, H);
    }

    function frame(time) {
        const dt = Math.min((time - (lastFrame || time)) / 1000, 0.04);
        lastFrame = time;
        if (!reducedMotion) angle += dt * 0.16;

        drawBackground();
        drawStars(time);
        drawGroundGlow();
        drawPointSet(SCENE.ground, angle, 0.92);
        drawPointSet(SCENE.tree, angle, 0.98);
        drawHeartGlow();
        drawPointSet(SCENE.heart, angle);
        drawLights(time);
        drawSnow(dt, time);
        drawVignette();

        requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
})();
</script>
</body>
</html>
"""


# ============================================================
#                  生成 HTML 文件（程序入口）
# ============================================================

def build_html():
    print("正在生成圣诞树粒子，请稍等……")

    scene = {
        "tree": gen_tree_points(),
        "ground": gen_ground_points(),
        "stars": gen_star_points(),
        "heart": gen_heart_points(),
        "lights": gen_lights(),
    }

    print("粒子生成完成，正在写入 HTML……")

    scene_json = json.dumps(
        scene,
        ensure_ascii=False,
        separators=(",", ":")
    )

    html_text = HTML_TEMPLATE
    html_text = html_text.replace(
        "__PAGE_TITLE__", html.escape(PAGE_TITLE)
    )
    html_text = html_text.replace(
        "__SUBTITLE__", html.escape(SUBTITLE)
    )
    html_text = html_text.replace(
        "__FOOTER_TEXT__", html.escape(FOOTER_TEXT)
    )
    html_text = html_text.replace(
        "__SCENE_DATA__", scene_json
    )

    output_path = Path(__file__).resolve().with_name(
        "index.html"
    )
    output_path.write_text(html_text, encoding="utf-8")

    print("\n圣诞树网页生成成功！")
    print(f"文件位置：{output_path}")
    print("双击 index.html 可在浏览器中打开，也可通过 GitHub Pages 发布。")


if __name__ == "__main__":
    build_html()
