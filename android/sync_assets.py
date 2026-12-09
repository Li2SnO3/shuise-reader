# 把 H5 同步进 Android 工程的 assets/www，然后由 Gradle 打进 APK。
# 在仓库根目录运行：python android/sync_assets.py

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DST = os.path.join(HERE, 'app', 'src', 'main', 'assets', 'www')

# 只带运行需要的文件，不带 README / 生成脚本
FILES = [
    'index.html',
    'manifest.webmanifest',
    'sw.js',
    'icon-192.png',
    'icon-512.png',
]


def main():
    os.makedirs(DST, exist_ok=True)
    # 清空旧内容，避免残留旧版 HTML
    for name in os.listdir(DST):
        p = os.path.join(DST, name)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)

    missing = []
    total = 0
    for f in FILES:
        src = os.path.join(ROOT, f)
        if not os.path.exists(src):
            missing.append(f)
            continue
        dst = os.path.join(DST, f)
        shutil.copy2(src, dst)
        size = os.path.getsize(dst)
        total += size
        print('  %-24s %8.1f KB' % (f, size / 1024))

    print('assets/www 共 %.1f KB' % (total / 1024))
    if missing:
        print('缺失：', ', '.join(missing))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
