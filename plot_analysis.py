# -*- coding: utf-8 -*-
import csv, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial']
rcParams['axes.unicode_minus'] = False

P = r'C:\Users\李阳熙\Desktop\挑战杯\比色读数测试.csv'
OUT = r'C:\Users\李阳熙\Desktop\挑战杯\H5读数工具\数据分析_文献图复现.png'

rows = []
with open(P, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append({k: (v if k == '图片' else float(v)) for k, v in r.items()})

x = np.arange(1, len(rows) + 1, dtype=float)
R = np.array([r['R'] for r in rows]); G = np.array([r['G'] for r in rows]); B = np.array([r['B'] for r in rows])
br = B / R
rg = R / G
rb = (R - B) / R
bn = B / (R + G + B)

def fit(xx, yy, deg=2):
    c = np.polyfit(xx, yy, deg)
    p = np.polyval(c, xx)
    r2 = 1 - ((yy - p) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
    return c, p, r2

c, p, r2 = fit(x, br)
res = br - p
sd = res.std(ddof=2)

# 去掉第 4 个点再拟合
mask = np.ones(len(x), bool); mask[3] = False
c2, p2, r22 = fit(x[mask], br[mask])
pred4 = np.polyval(c2, x[3])

fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.2), dpi=200)
fig.patch.set_facecolor('white')

# A: B/R
ax = axes[0][0]
ax.plot(x, p, '-', color='#2563eb', lw=2, label='二次拟合')
ax.plot(x, br, 'o', color='#0f172a', ms=7, label='实测')
ax.plot([x[3]], [br[3]], 'o', mfc='none', mec='#dc2626', ms=14, mew=2.5)
ax.annotate('第 4 框：反光/暗斑\n残差 −0.127', (x[3], br[3]), xytext=(x[3] + 1.4, br[3] - 0.06),
            fontsize=10, color='#dc2626',
            arrowprops=dict(arrowstyle='->', color='#dc2626', lw=1.2))
ax.set_title('B/R 随序号变化（R² = %.3f）' % r2, fontsize=13)
ax.set_xlabel('框序号'); ax.set_ylabel('B/R')
ax.grid(alpha=.25); ax.legend(fontsize=10, loc='lower right')

# B: 残差
ax = axes[0][1]
ax.axhline(0, color='#64748b', lw=1)
ax.axhline(2 * sd, color='#f59e0b', ls='--', lw=1.2, label='±2σ')
ax.axhline(-2 * sd, color='#f59e0b', ls='--', lw=1.2)
ax.bar(x, res, color=['#dc2626' if abs(v) > 2 * sd else '#94a3b8' for v in res], width=.65)
ax.set_title('拟合残差（σ = %.3f）' % sd, fontsize=13)
ax.set_xlabel('框序号'); ax.set_ylabel('残差')
ax.grid(alpha=.25, axis='y'); ax.legend(fontsize=10)

# C: 三通道
ax = axes[1][0]
ax.plot(x, R, 'o-', color='#dc2626', ms=4, lw=1.6, label='R')
ax.plot(x, G, 's-', color='#16a34a', ms=4, lw=1.6, label='G')
ax.plot(x, B, '^-', color='#2563eb', ms=4, lw=1.6, label='B')
ax.set_title('三个通道的原始值：B 几乎不动，R、G 下降', fontsize=13)
ax.set_xlabel('框序号'); ax.set_ylabel('通道均值（0–255）')
ax.grid(alpha=.25); ax.legend(fontsize=10)

# D: 各特征 R²
ax = axes[1][1]
names = ['B/R', '(R−B)/R', 'B/(R+G+B)', 'R/G', 'G/(R+G+B)']
vals = []
for y in [br, rb, bn, rg, G / (R + G + B)]:
    vals.append(fit(x, y)[2])
colors = ['#2563eb' if v == max(vals) else '#94a3b8' for v in vals]
bars = ax.barh(names[::-1], vals[::-1], color=colors[::-1])
for b, v in zip(bars, vals[::-1]):
    ax.text(v + 0.005, b.get_y() + b.get_height() / 2, '%.3f' % v, va='center', fontsize=10)
ax.set_xlim(0, 1.08)
ax.set_title('不同比值的拟合优度（二次）', fontsize=13)
ax.set_xlabel('R²')
ax.grid(alpha=.25, axis='x')

fig.suptitle('文献图复现：16 支比色管的读数分析', fontsize=16, y=0.98)
fig.text(0.5, 0.935, 'B/R 最稳定；第 4 框是离群点；动态范围仅 2.35 倍，噪声约等于一个步长',
         ha='center', fontsize=10.5, color='#475569')
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig(OUT, facecolor='white')
print('saved', OUT)
print('R2 full %.4f, R2 without #4 %.4f, pred4 %.4f, actual %.4f' % (r2, r22, pred4, br[3]))
print('step span %.4f, sd %.4f' % ((br.max() - br.min()) / 15, sd))
