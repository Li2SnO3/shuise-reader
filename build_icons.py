# -*- coding: utf-8 -*-
"""生成 PWA 图标：深色圆角底 + 四色窗口 + 水滴"""
import os
from PIL import Image, ImageDraw, ImageFont


def make(size, out):
    S = 4                      # 4x 超采样
    W = size * S
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 背景：深色圆角方
    r = int(W * 0.22)
    d.rounded_rectangle([0, 0, W - 1, W - 1], radius=r, fill=(11, 18, 32, 255))

    # 卡片白底（居中的横向矩形，比例 85.6:54）
    cw = int(W * 0.78)
    ch = int(cw * 54 / 85.6)
    cx, cy = (W - cw) // 2, (W - ch) // 2
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=int(W * 0.035),
                        fill=(250, 251, 252, 255), outline=(180, 190, 205, 255), width=max(2, W // 160))

    # 四个窗口
    colors = [(228, 205, 138), (226, 160, 196), (188, 214, 160), (236, 240, 245)]
    n = 4
    pad = int(cw * 0.10)
    gap = int(cw * 0.045)
    usable = cw - 2 * pad - gap * (n - 1)
    rad = usable // n // 2
    y = cy + ch // 2
    for i, col in enumerate(colors):
        x = cx + pad + rad + i * (2 * rad + gap)
        # 外环
        d.ellipse([x - rad - int(rad * 0.26), y - rad - int(rad * 0.26),
                   x + rad + int(rad * 0.26), y + rad + int(rad * 0.26)],
                  fill=(240, 230, 196, 255))
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col + (255,),
                  outline=(120, 135, 155, 200), width=max(1, W // 400))

    # 底部色标条
    sh = int(ch * 0.13)
    sw = int(cw * 0.055)
    sy = cy + ch - int(ch * 0.10) - sh
    sx = cx + pad
    for i in range(6):
        t = i / 5
        c = (int(238 - 70 * t), int(228 - 100 * t), int(178 - 100 * t))
        d.rectangle([sx + i * (sw + int(sw * 0.35)), sy,
                     sx + i * (sw + int(sw * 0.35)) + sw, sy + sh],
                    fill=c + (255,), outline=(200, 200, 200, 160), width=1)

    img = img.resize((size, size), Image.LANCZOS)
    img.save(out)
    print(out, img.size)


if __name__ == '__main__':
    base = r'C:\Users\李阳熙\Desktop\挑战杯\H5读数工具'
    make(192, os.path.join(base, 'icon-192.png'))
    make(512, os.path.join(base, 'icon-512.png'))
