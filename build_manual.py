# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r'C:\Users\李阳熙\Desktop\挑战杯\H5读数工具\H5使用手册_v2.docx'
IMG_UI = r'C:\Users\李阳熙\Desktop\挑战杯\H5读数工具\界面截图.png'

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(15.5)
sec.page_height = Cm(22.0)
sec.top_margin = Cm(1.6)
sec.bottom_margin = Cm(1.6)
sec.left_margin = Cm(1.8)
sec.right_margin = Cm(1.8)

st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(10.5)
st._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
st.paragraph_format.line_spacing = 1.35
st.paragraph_format.space_after = Pt(4)


def set_run(run, size=10.5, bold=False, color=None, font_cn='宋体'):
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_cn)
    if color:
        run.font.color.rgb = RGBColor(*color)


def para(text, size=10.5, bold=False, color=None, before=0, after=4, indent=None, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if indent is not None:
        p.paragraph_format.first_line_indent = Cm(indent)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_run(r, size, bold, color)
    return p


def heading(text, before=12, size=13):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run(r, size, True, (0x1F, 0x3A, 0x5F), '黑体')
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '2')
    bottom.set(qn('w:color'), '1F3A5F')
    pbdr.append(bottom)
    pPr.append(pbdr)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def cell_text(cell, text, size=9, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(text)
    set_run(r, size, bold)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        cell_text(c, h, 9, True, WD_ALIGN_PARAGRAPH.CENTER)
        shade(c, 'E8EEF5')
    for row in rows:
        tr = t.add_row()
        for i, v in enumerate(row):
            cell_text(tr.cells[i], v, 9, False, WD_ALIGN_PARAGRAPH.LEFT)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    return t


# ============ 封面 ============
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
r = p.add_run('H5 读数工具'); set_run(r, 22, True, (0x1F, 0x3A, 0x5F), '黑体')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
r = p.add_run('使用手册'); set_run(r, 16, True, (0x33, 0x33, 0x33), '黑体')

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(16)
r = p.add_run('2026-12-07  ·  给使用者看的版本，不是给评委看的')
set_run(r, 9, False, (0x77, 0x77, 0x77))

# ============ 一、你只需要四步 ============
heading('一、你只需要做四步', before=0)

table(
    ['步骤', '做什么', '关键点'],
    [
        ['① 拍照', '卡平放白纸上，手机竖直向下，15–20 cm', '点屏对焦后把亮度滑块往下拉一格'],
        ['② 选照片', '点左上「选择照片」', '选中后会出现在下方缩略图'],
        ['③ 点四个角', '左上 → 右上 → 右下 → 左下', '点错按 Esc 撤销，点完可拖动调整'],
        ['④ 读结果', '看右侧「四个窗口」', '氨氮/亚硝看 B/R，pH 看 R/G'],
    ],
    [2.4, 6.4, 5.4],
)

para('『四点标定』以外的按钮都不是必需的。色阶、基准、框选、CSV，等要用时再说。',
     size=10, color=(0x88, 0x44, 0x22), before=6)

# ============ 二、逐步详解 ============
heading('二、逐步怎么做')

para('第 1 步：拍照', bold=True, size=11, before=4)
para('把卡放在白纸上（不要花背景），手机竖直向下，离卡 15–20 cm，让卡占画面 2/3 左右。', indent=0.6)
para('点屏幕对准卡片，出现亮度滑块后，往下拉一格——这是为了防止过曝。然后按快门。', indent=0.6)

para('第 2 步：选照片', bold=True, size=11, before=6)
para('点左上角蓝色的「选择照片」，选刚拍的那张。照片会出现在下方的缩略图条里。', indent=0.6)

para('第 3 步：点四个角', bold=True, size=11, before=6)
para('按顺序点卡片四角的黑色方块：左上 → 右上 → 右下 → 左下。', indent=0.6)
para('点完第四个，屏幕上会自动出现：', indent=0.6)
para('· 绿色框 —— 6 级色标（用来做色彩校正）', indent=1.0, size=10)
para('· 黄色框 —— 白参考块', indent=1.0, size=10)
para('· 红色框 —— 黑参考块', indent=1.0, size=10)
para('· 三个蓝圈 —— 氨氮 / 亚硝酸盐 / pH 三个窗口', indent=1.0, size=10)
para('点错了：按 Esc 撤销上一个；四个都点完后，可以直接拖动那个圆点调整位置。', indent=0.6, before=4)

para('第 4 步：读结果', bold=True, size=11, before=6)
para('看右侧「三个窗口（已校正）」那一栏。每个窗口给三个数和三个比值：', indent=0.6)

table(
    ['显示项', '意思', '怎么用'],
    [
        ['R / G / B', '红/绿/蓝三通道值（0–255）', '原始数据，一般不用管'],
        ['B/R', '蓝比红', '氨氮、亚硝酸盐看这个'],
        ['R/G', '红比绿', 'pH 看这个'],
        ['(R−B)/R', '归一化差值', '和 B/R 等价，备用'],
    ],
    [3.0, 6.0, 5.2],
)

para('哪个比值随浓度变化最单调，就用哪个。做完标准曲线就知道了。', indent=0.6, before=4)

# ============ 三、建标准曲线（新增核心章节） ============
heading('三、建标准曲线：让工具直接出浓度')

para('上面四步只是把照片变成「比值」。要让工具直接告诉你「多少 mg/L」，还要多做一次标准曲线——但只做一次，之后每次拍照都能用。', indent=0.6)

para('第一次：用已知浓度的标准液', bold=True, size=11, before=6)
para('① 配 6 个浓度（氨氮 0 / 0.2 / 0.5 / 1.0 / 1.5 / 2.0 mg/L），每个点做 3 支管；', indent=0.6)
para('② 按前面四步各拍一张，点四角，读出 B/R；', indent=0.6)
para('③ 在右侧「标准曲线」卡片里，指标选「氨氮」，比值选「B/R」；', indent=0.6)
para('④ 逐行填：左边填浓度，右边填对应的 B/R。点「用当前读数」可以把当前照片的 B/R 直接填进去，不用手抄；', indent=0.6)
para('⑤ 填完点「拟合」。下面会显示方程和 R²。', indent=0.6)

para('拟合阶数怎么选', bold=True, size=11, before=6)
para('默认「自动」。规则是：线性 R² ≥ 0.999 就用线性，达不到就让二次去试。', indent=0.6)
para('分析化学里 R² ≥ 0.999 是很常见的要求，达不到通常说明曲线有系统弯曲，硬套直线会带来偏差。', indent=0.6, size=10, color=(0x55, 0x55, 0x55))
para('想看两种差多少：拟合后会显示「对比：线性 R²=…　二次 R²=…」，自己判断。', indent=0.6)

para('之后每次：直接出浓度', bold=True, size=11, before=6)
para('拍一张样品 → 四个窗口出来 → 下方「定量结果」直接给你 mg/L，并标出「在范围内 / 超参考值 / 超出曲线范围」。', indent=0.6)
para('曲线存在浏览器本地，关掉再打开还在；换手机或清缓存要重填一次。', indent=0.6, size=10, color=(0x55, 0x55, 0x55))

para('判定阈值从哪来（答辩会被问）', bold=True, size=11, before=6)
table(
    ['指标', '阈值', '依据'],
    [
        ['氨氮', '1.0 mg/L', 'GB 11607-89 非离子氨 ≤0.02；pH 7.5 时约折总氨氮 1.1，取 1.0 保守'],
        ['亚硝酸盐', '0.1 mg/L', '养殖实践控制目标 <0.1；国标无此项限值'],
        ['pH', '不判定', '只报数值'],
    ],
    [2.6, 2.8, 8.8],
)
para('阈值写在界面提示里，改一行代码就能调。不是拍脑袋定的，答辩时能说清楚。', indent=0.6, before=4,
     size=10, color=(0x55, 0x55, 0x55))

# ============ 四、三个必须知道的提醒 ============
heading('四、三个必须知道的提醒')

para('① 看到红字「通道饱和」，立刻重拍', bold=True, size=11, color=(0xA3, 0x1D, 0x1D))
para('这说明照片过曝了，某个通道的值被顶到 255，颜色信息已经丢失。白平衡和色标都救不回来——那张照片不能用了。', indent=0.6)
para('对策：重新拍，拍之前把亮度滑块往下拉一格。', indent=0.6)

para('② 不要点「设为基准」，除非做跨光照对比', bold=True, size=11, before=6, color=(0xA3, 0x1D, 0x1D))
para('基准是给「要在不同光照下互相比对」用的。日常读数用不上；做 5 台手机一致性实验时才需要。', indent=0.6)

para('③ 曲线填完一定要点「拟合」', bold=True, size=11, before=6, color=(0xA3, 0x1D, 0x1D))
para('只填点不点拟合，工具不会出浓度——它会显示「未建曲线」。改了任一个数都会让曲线失效，要重新点。', indent=0.6)

# ============ 五、先验证两件事 ============
heading('五、你先要验证的两件事')

para('第一件：四点能不能点准', bold=True, size=11)
para('点完四个角，看屏幕上的绿框是不是正好套在色标上、蓝圈是不是正好在窗口中心。', indent=0.6)
para('· 套准了 → 说明版式坐标对，可以直接用', indent=1.0, size=10)
para('· 套歪了 → 记录歪多少（偏左/偏右、框比色标大还是小），告诉我，我改代码里的坐标', indent=1.0, size=10)
para('这一件必须先做，否则后面全是错的。', indent=0.6, before=3, bold=True, color=(0x88, 0x44, 0x22))

para('第二件：同一个样品拍两次，看差别', bold=True, size=11, before=8)
para('同一个窗口、同一个样品，拍两张，各读一次。', indent=0.6)
para('· 差 < 3%（比如 B/R 是 0.65 和 0.66）→ 稳定性合格', indent=1.0, size=10)
para('· 差 > 10%（比如 0.60 和 0.70）→ 拍照方法有问题，检查距离、角度、光照', indent=1.0, size=10)

# ============ 五、界面各部分是什么 ============
heading('六、界面上每个按钮是干什么的')

table(
    ['按钮 / 区域', '作用', '现在要不要用'],
    [
        ['选择照片', '载入一张或多张照片', '✅ 每次都用'],
        ['四点标定', '默认模式，点四角自动采样', '✅ 保持选中'],
        ['自由框选', '不用标定，手动拉框读数', '⭕ 备用'],
        ['载入示例', '生成 3 张模拟卡，测工具本身', '⭕ 想试一下时用'],
        ['清空', '清掉所有照片', '⭕ 偶尔'],
        ['设为基准', '把当前色标存成基准', '❌ 日常不用，做跨光照对比时才用'],
        ['清除基准', '删掉基准', '❌ 同上'],
        ['标准曲线 · 拟合', '用填好的点算曲线方程', '✅ 建曲线时点一次'],
        ['标准曲线 · 用当前读数', '把当前窗口的比值填进表里', '✅ 建曲线时省手抄'],
        ['框边长滑杆', '自由框选模式下改框大小', '⭕ 自由框选时才用'],
        ['导出 CSV', '导出全部读数 + 当前曲线', '⭕ 备份或做图时用'],
    ],
    [3.4, 6.0, 4.8],
)

# ============ 七、算法原理 ============
heading('七、它在后台做了什么（了解即可）')

para('三个环节，对应你脑子里的思路：', indent=0.6)

para('① 色阶校准（白平衡）', bold=True, size=10.5, before=4)
para('用白块和黑块，把每个通道拉回 0–255：校正值 = (测量值 − 黑) / (白 − 黑) × 255。这一步去掉光照强度和手机增益的影响。', indent=0.6)

para('② 色阶校准（色彩映射）', bold=True, size=10.5, before=4)
para('用 6 级色标做最小二乘，解一个 3×4 的色彩映射矩阵，把当前拍摄的颜色映射回「标准光源下的颜色」。肉眼看两边颜色一样，这一步把它变成数字上的相等。', indent=0.6)

para('③ 识别样品的 RGB 比值', bold=True, size=10.5, before=4)
para('在四个窗口里各取像素平均，算 B/R 或 R/G。这就是标准曲线的纵坐标。', indent=0.6)

para('④ 基体空白校正', bold=True, size=10.5, before=4)
para('三个指标窗各自除以空白窗（逐通道）：校正值 = 窗口值 ÷ 空白值 × 255。透射率相除等于吸光度相减，这样水样自身带的一点黄、一点绿就被消掉了，相当于把样品变成「透明样品」。', indent=0.6)
para('注意：是「除」不是「减」。直接减 RGB 会把暗处的误差放大。', indent=0.6, size=10, color=(0x88, 0x44, 0x22))

para('⑤ 反解浓度', bold=True, size=10.5, before=4)
para('有了比值，用标定好的曲线反解浓度。线性直接除，二次求根取落在标定范围内的那个根；两个根都在范围内时取靠近中点的；都不在范围内就判「超出曲线范围」，不给假数。', indent=0.6)

# ============ 八、出问题怎么办 ============
heading('八、出问题了怎么办')

table(
    ['现象', '原因', '怎么办'],
    [
        ['点完四角，框全歪了', '卡在画面里不是正放的，或四角点错了', '重拍，让卡边与画面平行；或重新点四个角'],
        ['框套歪但四角是对的', '版式坐标需要微调', '记下歪的方向和程度，告诉我改代码'],
        ['四个窗口都是「—」', '四角没点完，或点得太靠外', '补点，或把点挪到黑块中心'],
        ['出现「通道饱和」', '照片过曝', '重拍，亮度滑块往下拉'],
        ['两个窗口数字一样（说明点到了同一处）', '点四角时点到了同一处', '重新点，四个角要分开'],
        ['填完点没反应', '只填点、没点「拟合」', '点「拟合」按钮'],
        ['浓度显示「超出曲线范围」', '比值落在标定区间之外，外推不可靠', '稀释样品后重测，或补做更高浓度点'],
        ['关掉再开曲线没了', '换了浏览器/手机，或清了缓存', '曲线存在本地，重填一次即可'],
        ['手机上打不开', '还没部署到网上', '先部署（见 README），或用电脑打开'],
    ],
    [3.6, 5.2, 5.4],
)

# ============ 九、手机上怎么用 ============
heading('九、手机上怎么用')

para('H5 是个网页，需要一个网址才能在手机上打开。两个办法：', indent=0.6)

para('办法 A：部署到 GitHub Pages（长期用）', bold=True, size=10.5, before=4)
para('把 index.html 传到 GitHub 仓库 → Settings → Pages → 选 main 分支根目录 → 得到 https://用户名.github.io/仓库名/ 的网址 → 用草料二维码转成二维码贴卡盒上。', indent=0.6)

para('办法 B：笔记本热点 + 本地服务（答辩现场保底）', bold=True, size=10.5, before=4)
para('在 index.html 所在目录运行 python -m http.server 8000，手机连笔记本热点后访问 http://笔记本IP:8000/index.html。不依赖外网。', indent=0.6)

# 结尾
para('', before=10)
para('看完这一页，你就知道怎么用了。剩下的不用管。', size=11, bold=True,
     align=WD_ALIGN_PARAGRAPH.CENTER, color=(0x1F, 0x3A, 0x5F))

doc.save(OUT)
print('saved', OUT, os.path.getsize(OUT))
