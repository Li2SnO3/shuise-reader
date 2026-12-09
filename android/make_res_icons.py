# -*- coding: utf-8 -*-
"""生成 Android 的 launcher 图标（mipmap 各密度）"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'icon-512.png')

# mipmap 密度 -> 边长
SIZES = {
    'mipmap-mdpi': 48,
    'mipmap-hdpi': 72,
    'mipmap-xhdpi': 96,
    'mipmap-xxhdpi': 144,
    'mipmap-xxxhdpi': 192,
}

RES = os.path.join(HERE, 'app', 'src', 'main', 'res')


def main():
    if not os.path.exists(SRC):
        print('缺少源图标', SRC)
        return 1
    base = Image.open(SRC).convert('RGBA')
    for folder, size in SIZES.items():
        out_dir = os.path.join(RES, folder)
        os.makedirs(out_dir, exist_ok=True)
        img = base.resize((size, size), Image.LANCZOS)
        p = os.path.join(out_dir, 'ic_launcher.png')
        img.save(p)
        p2 = os.path.join(out_dir, 'ic_launcher_round.png')
        img.save(p2)
        print('%-16s %dpx' % (folder, size))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
