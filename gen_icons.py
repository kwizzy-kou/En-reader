# -*- coding: utf-8 -*-
"""生成 App 图标（渐变底 + Aa + 发音声波），输出 512/192/180 三档 PNG。"""
import os
from PIL import Image, ImageDraw, ImageFont

SIZE = 512
C1 = (67, 97, 238)     # #4361ee
C2 = (123, 91, 255)    # #7b5bff
OUT_DIR = 'icons'

FONT_PATH = 'C:/Windows/Fonts/georgiab.ttf'
FONT_FALLBACK = 'C:/Windows/Fonts/georgia.ttf'


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size):
    img = Image.new('RGB', (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            px[x, y] = lerp(C1, C2, t)
    return img


def draw_waves(draw, cx, cy, r_base, color, width):
    # 三根弧线，模拟发音声波
    for i in range(3):
        r = r_base + i * int(r_base * 0.55)
        bbox = [cx - r, cy - r, cx + r, cy + r]
        draw.arc(bbox, start=300, end=60, fill=color, width=width)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    img = gradient(SIZE)
    draw = ImageDraw.Draw(img)

    # 载入字体
    font_path = FONT_PATH if os.path.exists(FONT_PATH) else FONT_FALLBACK
    try:
        font = ImageFont.truetype(font_path, int(SIZE * 0.40))
    except Exception:
        font = ImageFont.load_default()

    # 居中绘制 "Aa"
    text = 'Aa'
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (SIZE - tw) / 2 - bbox[0]
    y = (SIZE - th) / 2 - bbox[1] - int(SIZE * 0.02)
    draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))

    # 右下角发音声波
    wave_cx = int(SIZE * 0.72)
    wave_cy = int(SIZE * 0.72)
    r_base = int(SIZE * 0.075)
    draw_waves(draw, wave_cx, wave_cy, r_base, (255, 255, 255, 235), int(SIZE * 0.035))

    # 输出三档尺寸
    for s in (512, 192, 180):
        out = img.resize((s, s), Image.LANCZOS)
        out.save(os.path.join(OUT_DIR, f'icon-{s}.png'))
        print('saved', f'icon-{s}.png')


if __name__ == '__main__':
    main()
