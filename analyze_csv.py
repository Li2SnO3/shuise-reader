# -*- coding: utf-8 -*-
import csv, math
import numpy as np

P = r'C:\Users\李阳熙\Desktop\挑战杯\比色读数测试.csv'
rows = []
with open(P, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        rows.append({k: (v if k in ('图片',) else float(v)) for k, v in r.items()})

x = np.arange(1, len(rows) + 1, dtype=float)


def feat(name, fn):
    return np.array([fn(r) for r in rows], dtype=float)


R = feat('R', lambda r: r['R'])
G = feat('G', lambda r: r['G'])
B = feat('B', lambda r: r['B'])

feats = {
    'B/R': B / R,
    'R/G': R / G,
    '(R-B)/R': (R - B) / R,
    'B/(R+G+B)': B / (R + G + B),
    'G/(R+G+B)': G / (R + G + B),
}

def rank(a):
    order = np.argsort(a)
    ranks = np.empty_like(order, dtype=float)
    ranks[order] = np.arange(len(a))
    return ranks

def spearman(a, b):
    ra, rb = rank(a), rank(b)
    ra = ra - ra.mean(); rb = rb - rb.mean()
    return float((ra * rb).sum() / math.sqrt((ra**2).sum() * (rb**2).sum()))

def fit_quad(y):
    c = np.polyfit(x, y, 2)
    p = np.polyval(c, x)
    ss_res = ((y - p) ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    return c, 1 - ss_res / ss_tot, p

print('n =', len(rows))
print('%-12s %8s %8s %8s %8s %8s' % ('feature', 'min', 'max', 'range', 'spearman', 'R2_quad'))
for name, y in feats.items():
    c, r2, p = fit_quad(y)
    print('%-12s %8.3f %8.3f %8.2fx %8.3f %8.4f' % (name, y.min(), y.max(), y.max() / max(1e-9, y.min()), spearman(x, y), r2))

# B/R 细节
y = feats['B/R']
c, r2, p = fit_quad(y)
print('\nB/R 二次拟合: y = %.5f x^2 + %.5f x + %.5f, R2 = %.4f' % (c[0], c[1], c[2], r2))
res = y - p
sd = res.std(ddof=2)
print('残差标准差 = %.4f' % sd)
for i in range(len(rows)):
    flag = '  <-- 超 2σ' if abs(res[i]) > 2 * sd else ''
    print('  框%2d  y=%.4f  fit=%.4f  残差=%+.4f%s' % (i + 1, y[i], p[i], res[i], flag))

# 单调性
def violations(y):
    d = np.diff(y)
    return int((d < 0).sum()) if y[-1] > y[0] else int((d > 0).sum())

print('\n单调性（违序次数 / 15）:')
for name, y in feats.items():
    print('  %-12s %d' % (name, violations(y)))

# 线性拟合对比
for name, y in feats.items():
    c1 = np.polyfit(x, y, 1); p1 = np.polyval(c1, x)
    r2 = 1 - ((y - p1) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    print('%-12s 线性 R2 = %.4f' % (name, r2))
