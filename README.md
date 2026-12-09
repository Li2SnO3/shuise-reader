# 水色读数 · 水质快检比色读数工具

> 手机拍摄干化学检测卡 → 四点标定 → 白/黑参考 + 6 级色标校正 → 输出氨氮、亚硝酸盐、pH 浓度
>
> 面向校园景观水与观赏水的现场定量，个人独立开源项目

**纯前端，单文件，无依赖，无后端，无网络请求。照片不出手机，可离线使用。**

---

## 它解决什么问题

国标比色法（HJ 535 纳氏试剂法、GB 7493 重氮偶联法）在现场做不了三件事：

1. **配液**——强碱强酸试剂要现配，现场不安全；
2. **建标准曲线**——每次都要配系列、画曲线；
3. **判读**——肉眼比色卡只能给"大概多深"，给不出数。

本工具负责第 3 件事的数字化：把"一张照片"变成"一串可算的数"，并反解成浓度。

配套的干化学卡把这个过程做成耗材——试剂预浸在玻纤垫上，加水即测。本仓库只有**读数端**。

## 三个技术要点

| 要点 | 做法 | 为什么 |
|---|---|---|
| **四点透视校正** | 点卡片四角定位块，解 4 点单应矩阵 | 手机不可能拍得方正，不校正则每次采样位置都偏 |
| **白/黑参考 + 6 级色标** | 每通道 `(x−B)/(W−B)×255`，再用色标解 3×4 最小二乘色彩映射 | 消光照强度、色温、不同手机白平衡差异。**因此不需要暗盒** |
| **基体空白扣除** | 第 4 窗只加样品水不加试剂，三指标窗逐通道**相除** | 水样自带黄绿，不扣则结果偏高。相除而非相减：透射率相除 ≡ 吸光度相减 |

## 关键设计说明

### 为什么是"除"不是"减"

同一光强下 `T = I/I₀`，吸光度 `A = −lg T`。
扣基体空白等价于 `A_校正 = A_样品 − A_空白 = −lg(T_样品 / T_空白)`。

所以对 RGB 做**逐通道相除**才是对的。直接减 RGB 会把暗处误差放大。

### 为什么不用暗盒

暗盒做三件事：挡杂光、固定距离、匀光。本工具用三样东西各自替代：

- 挡杂光 → 白纸背景（福大比色法用白复印纸做到 R²=0.987，无暗箱）
- 固定距离 → 四角定位块，按卡占画面比例反推
- 匀光 → 卡上白/黑块 + 6 级色标（HueDx 证明色彩校正可把精密度 CV 降约一半）

代价：跨设备 CV 目标定 **≤15%**，不承诺 8%。

### 为什么会检测"通道饱和"

某通道到达 255 就是过曝，信息已丢失，白平衡和色标都救不回来。
工具会直接标红要求重拍，**不给假结果**。这是刻意的：宁可报错，不输出不可信的数。

### 拟合阶数怎么选

默认"自动"：线性 R² ≥ 0.999 用线性，否则让二次试。
分析化学里 R² ≥ 0.999 是常见要求，达不到通常说明有系统弯曲，硬套直线会带偏差。
也可以手动强制线性/二次，界面会同时显示两种的 R² 供对比。

## 用法

### 一、直接用（网页版）

浏览器打开 `index.html` 即可。建议 Chrome / Edge。

### 二、添加到手机主屏幕（PWA）

部署到任意静态托管（GitHub Pages、Vercel、对象存储均可），手机打开后：

- **Android Chrome**：菜单 →「安装应用」/「添加到主屏幕」
- **iOS Safari**：分享 →「添加到主屏幕」

装好后有独立图标、全屏运行、**断网也能用**（Service Worker 预缓存）。

### 三、APK

本仓库带一个 WebView 壳工程，推送到 GitHub 后由 Actions 自动编译：

```
Actions → Build APK → 下载 shuise-apk 工件
```

本机不需要装 JDK / Android SDK。

## 操作流程（四步）

1. **拍照**：卡平放白纸上，手机竖直向下 15–20 cm，点屏对焦后把亮度滑块**往下拉一格**（防过曝）
2. **选照片**
3. **点四个角**：左上 → 右上 → 右下 → 左下（Esc 撤销，点完可拖动）
4. **读结果**：右侧四个窗口给出 R/G/B 与 B/R、R/G、(R−B)/R

要出浓度，再做一次标准曲线（只需一次）：填浓度与比值 → 点「拟合」→ 之后每张照片直接出 mg/L。

详细步骤见 [H5使用手册_v2.pdf](H5使用手册_v2.pdf)。

## 判定阈值从哪来

| 指标 | 阈值 | 依据 |
|---|---|---|
| 氨氮 | 1.0 mg/L | GB 11607-89 非离子氨 ≤0.02 mg/L；pH 7.5 时约折总氨氮 1.1，取 1.0 保守 |
| 亚硝酸盐 | 0.1 mg/L | 养殖实践控制目标 <0.1；**现行渔业与淡水养殖标准均未设此项限值** |
| pH | 不判定 | 只报数值 |

注意：纳氏法测的是**总氨氮**，GB 11607 限的是**非离子氨**，两者差一个 pH 决定的解离比例。
pH 7.0 → 约 4.0 mg/L；7.5 → 约 1.1；8.0 → 约 0.36；8.5 → 约 0.13。
**这是卡上必须同时测 pH 的原因。**

## 已知边界

- 曲线与基准存在浏览器 `localStorage`，换设备/清缓存需重填
- 手机拍照的 RGB 是宽谱响应，**不是吸光度**；本工具用的是经验标准曲线，不是比尔定律的直接代入
- 亚硝酸盐低浓度显色弱，实际检出限需实验确认（目标 0.01 mg/L）
- 单区有效光程约 6.9 mm（双程），靠卡结构实现，与软件无关

## 文件

| 文件 | 说明 |
|---|---|
| `index.html` | 全部逻辑（单文件，约 71 KB） |
| `manifest.webmanifest` / `sw.js` / `icon-*.png` | PWA：可安装、离线 |
| `H5使用手册_v2.pdf` | 7 页使用手册 |
| `android/` | WebView 壳工程（Gradle） |
| `.github/workflows/build-apk.yml` | 云端编译 APK |
| `build_icons.py` / `android/sync_assets.py` | 图标生成、H5 同步进 assets |

## 引用与依据

- 林丁悦, 等. "氟"光掠影——手机摄影解锁氟元素密码. 大学化学, 2026, 41(X). （白纸背景手机比色的直接对照）
- Fridley G E, Le H, Yager P. Highly Sensitive Immunoassay Based on Controlled Rehydration of Patterned Reagents in a 2-Dimensional Paper Network. Anal. Chem., 2014, 86(13): 6447–6453.
- Carrilho E, Martinez A W, Whitesides G M. Understanding Wax Printing. Anal. Chem., 2009, 81(16): 7091–7095.
- Kim S D, Koo Y, Yun Y. A Smartphone-Based Automatic Measurement Method for Colorimetric pH Detection Using a Color Adaptation Algorithm. Sensors, 2017, 17(7): 1604.
- Elsenety M M, et al. Facile and highly precise pH-value estimation using common pH paper based on machine learning. Sci. Rep., 2022, 12: 22584.
- Xiong X L, et al. Efficient and Accurate pH Determination with pH Test Strips Based on Machine Learning. Anal. Chem., 2024, 96: 11498–11507.
- Menon N, et al. Development of a smartphone enabled, paper-based quantitative diagnostic assay using the HueDx color correction system. PLOS ONE, 2024, 19(10): e0311343.
- GB 11607-89 渔业水质标准；NY 5051-2001 无公害食品 淡水养殖用水水质
- HJ 535-2009 水质 氨氮的测定 纳氏试剂分光光度法；GB 7493-87 水质 亚硝酸盐氮的测定 分光光度法

## 许可

MIT。竞赛作品的读数端，欢迎复用与改进；引用时请注明来源。
