#!/usr/bin/env python3
"""Build the flagship 18-slide deep-dive presentation for the 2026 RSI Academic Survey.

Outputs:
  slides/RSI_Academic_Survey_2026_DeepDive.pptx

Design principles:
  - 16:9 widescreen (13.333 in x 7.5 in)
  - Executive Academic-Systems visual hierarchy (Deep Navy / Deep Teal / Slate / Emerald / Amber / Purple)
  - Zero-distortion aspect-ratio image fitting for all synthesis charts and verified original arXiv figures
  - Dense, quantitative, non-superficial technical content with equations, ablations, and presenter notes
"""

from __future__ import annotations

import pathlib
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "survey" / "figures"
ORIG_DIR = FIG_DIR / "originals"
OUT_PPTX = ROOT / "slides" / "14_RSI_Academic_Survey_2026_DeepDive.pptx"

FONT_MAIN = "Noto Sans CJK SC"
FONT_MONO = "Noto Sans Mono CJK SC"

# Palette
C_DARK_BG   = RGBColor(0x0F, 0x17, 0x2A)  # Slate 900
C_NAVY      = RGBColor(0x1E, 0x27, 0x61)  # Deep Navy
C_TEAL      = RGBColor(0x0F, 0x5B, 0x78)  # Deep Teal
C_CYAN      = RGBColor(0x0E, 0xA5, 0xE9)  # Accent Sky
C_GREEN     = RGBColor(0x13, 0x73, 0x33)  # Verified Evidence Green
C_AMBER     = RGBColor(0xB0, 0x60, 0x00)  # Bottleneck Amber
C_RED       = RGBColor(0xB9, 0x1C, 0x1C)  # Risk / Alert Red
C_PURPLE    = RGBColor(0x6D, 0x28, 0xD9)  # Meta-Evolution Purple
C_CANVAS    = RGBColor(0xF8, 0xFA, 0xFC)  # Clean Light Canvas
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_TEXT      = RGBColor(0x1E, 0x29, 0x3B)  # Slate 800
C_MUTED     = RGBColor(0x64, 0x74, 0x8B)  # Slate 500
C_BORDER    = RGBColor(0xCB, 0xD5, 0xE1)  # Slate 300
C_SOFT_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
C_SOFT_TEAL = RGBColor(0xEC, 0xFE, 0xFF)
C_SOFT_GRN  = RGBColor(0xE6, 0xF4, 0xEA)
C_SOFT_AMB  = RGBColor(0xFF, 0xF8, 0xE1)
C_SOFT_PUR  = RGBColor(0xF5, 0xF3, 0xFF)
C_SOFT_RED  = RGBColor(0xFE, 0xF2, 0xF2)
C_ROW_ALT   = RGBColor(0xF1, 0xF5, 0xF9)

SLIDE_W = 13.333
SLIDE_H = 7.5


def new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    return prs


def add_blank(prs: Presentation, bg_color: RGBColor = C_CANVAS):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = bg_color
    return slide


def set_notes(slide, text: str) -> None:
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.clear()
    tf.text = text.strip()


def add_rect(
    slide, x: float, y: float, w: float, h: float,
    fill: RGBColor | None = C_WHITE,
    border: RGBColor | None = C_BORDER,
    border_pt: float = 0.75,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_text_box(
    slide, x: float, y: float, w: float, h: float,
    text: str = "", size: float = 11.5, bold: bool = False,
    color: RGBColor = C_TEXT, align=PP_ALIGN.LEFT,
    font: str = FONT_MAIN, valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_rich_bullets(
    slide, x: float, y: float, w: float, h: float,
    items: list[tuple[str, str, RGBColor]],
    font_size: float = 10.8,
    body_color: RGBColor = C_TEXT,
    space_after: float = 4.5,
    line_spacing: float = 1.16,
    bullet_char: str = "▸ ",
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body, col) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if bullet_char:
            rb = p.add_run()
            rb.text = bullet_char
            rb.font.name = FONT_MAIN
            rb.font.size = Pt(font_size)
            rb.font.bold = True
            rb.font.color.rgb = col
        if lead:
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = col
        if body:
            rt = p.add_run()
            rt.text = body
            rt.font.name = FONT_MAIN
            rt.font.size = Pt(font_size)
            rt.font.bold = False
            rt.font.color.rgb = body_color
    return tb


def add_header(slide, section_tag: str, title: str, subtitle: str, page_num: int, total_pages: int = 18):
    # Top accent strip
    add_rect(slide, 0, 0, SLIDE_W, 0.08, fill=C_NAVY, border=None)
    add_rect(slide, 0, 0, 3.1, 0.08, fill=C_CYAN, border=None)
    # Section pill
    pill = add_rect(slide, 0.45, 0.19, 2.32, 0.27, fill=C_NAVY, border=None, rounded=True)
    tf = pill.text_frame
    tf.margin_left = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = section_tag
    r.font.name = FONT_MAIN
    r.font.size = Pt(8.6)
    r.font.bold = True
    r.font.color.rgb = C_WHITE
    # Title & subtitle (adaptive font size prevents wrapping onto subtitle)
    eff_len = sum(1.0 if ord(ch) > 127 else 0.55 for ch in title)
    title_pt = 18.2 if eff_len <= 28 else (16.8 if eff_len <= 33 else 15.5)
    add_text_box(slide, 2.88, 0.14, 10.00, 0.38, title, size=title_pt, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_text_box(slide, 0.45, 0.54, 12.4, 0.28, subtitle, size=10.2, bold=False, color=C_MUTED)
    # Thin divider
    add_rect(slide, 0.45, 0.85, 12.43, 0.015, fill=C_BORDER, border=None)
    # Footer
    add_rect(slide, 0.45, 7.12, 12.43, 0.012, fill=C_BORDER, border=None)
    add_text_box(
        slide, 0.45, 7.15, 9.6, 0.26,
        "递归自我改进（RSI）学术综述与异构计算体系结构研究（2026） · github.com/backyes/rsi-survey",
        size=8.2, color=C_MUTED,
    )
    add_text_box(
        slide, 11.4, 7.15, 1.48, 0.26,
        f"{page_num:02d} / {total_pages:02d}",
        size=8.6, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT,
    )


def add_card(
    slide, x: float, y: float, w: float, h: float,
    title: str, accent: RGBColor = C_NAVY, bg: RGBColor = C_WHITE,
    title_size: float = 11.2,
):
    add_rect(slide, x, y, w, h, fill=bg, border=C_BORDER, border_pt=0.75, rounded=True)
    add_rect(slide, x, y, w, 0.30, fill=accent, border=None, rounded=False)
    add_text_box(
        slide, x + 0.08, y + 0.02, w - 0.16, 0.26,
        title, size=title_size, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE,
    )


def add_picture_fit(
    slide, img_path: pathlib.Path,
    x: float, y: float, max_w: float, max_h: float,
    caption: str = "", card_bg: RGBColor = C_WHITE, border: RGBColor = C_BORDER,
):
    add_rect(slide, x, y, max_w, max_h, fill=card_bg, border=border, border_pt=0.75, rounded=True)
    cap_h = 0.27 if caption else 0.0
    pad = 0.07
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad - cap_h
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(avail_w / iw, avail_h / ih)
    pw, ph = iw * ratio, ih * ratio
    px = x + pad + (avail_w - pw) / 2.0
    py = y + pad + (avail_h - ph) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    if caption:
        add_text_box(
            slide, x + 0.06, y + max_h - cap_h - 0.02, max_w - 0.12, cap_h,
            caption, size=7.8, bold=False, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        )


def _set_cell_border(cell, color_hex="CBD5E1", width_emu="6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", width_emu)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = OxmlElement("a:solidFill")
        srgbClr = OxmlElement("a:srgbClr")
        srgbClr.set("val", color_hex)
        solidFill.append(srgbClr)
        ln.append(solidFill)
        tcPr.append(ln)


def add_table(
    slide, x: float, y: float, w: float, h: float,
    rows: list[list[str]], col_widths: list[float],
    font_size: float = 9.0, header_bg: RGBColor = C_NAVY,
):
    n_rows, n_cols = len(rows), len(rows[0])
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    total_cw = sum(col_widths)
    for c_idx, cw in enumerate(col_widths):
        tbl.columns[c_idx].width = Inches(w * cw / total_cw)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = header_bg
            else:
                cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 1 else C_ROW_ALT
            _set_cell_border(cell)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.line_spacing = 1.08
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size if r_idx > 0 else font_size + 0.3)
            r.font.bold = (r_idx == 0 or c_idx == 0)
            r.font.color.rgb = C_WHITE if r_idx == 0 else (C_NAVY if c_idx == 0 else C_TEXT)
    return tbl_shape


def add_kpi_strip(slide, x: float, y: float, w: float, h: float, kpis: list[tuple[str, str, RGBColor]]):
    gap = 0.14
    n = len(kpis)
    cw = (w - gap * (n - 1)) / n
    for i, (num, label, col) in enumerate(kpis):
        cx = x + i * (cw + gap)
        add_rect(slide, cx, y, cw, h, fill=C_WHITE, border=C_BORDER, border_pt=0.75, rounded=True)
        add_rect(slide, cx, y, 0.08, h, fill=col, border=None)
        add_text_box(slide, cx + 0.14, y + 0.05, cw - 0.18, 0.36, num, size=15.5, bold=True, color=col)
        add_text_box(slide, cx + 0.14, y + 0.40, cw - 0.18, h - 0.43, label, size=8.6, color=C_TEXT, line_spacing=1.08)


# ==============================================================================
# SLIDE BUILDERS (18 DEEP-DIVE TECHNICAL SLIDES)
# ==============================================================================

def build_deck():
    prs = new_prs()

    # ------------------------------------------------------------------
    # SLIDE 1: COVER (Dark Navy Executive Academic Keynote)
    # ------------------------------------------------------------------
    s = add_blank(prs, C_DARK_BG)
    # Decorative geometric accent bars
    add_rect(s, 0, 0, 0.22, SLIDE_H, fill=C_CYAN, border=None)
    add_rect(s, 0.22, 0, 0.08, SLIDE_H, fill=C_TEAL, border=None)
    add_rect(s, 0.85, 1.05, 3.6, 0.34, fill=C_TEAL, border=None, rounded=True)
    add_text_box(s, 0.92, 1.07, 3.45, 0.30, "ACADEMIC SURVEY & SYSTEMS DEEP DIVE · 2026", size=9.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)

    add_text_box(
        s, 0.85, 1.62, 11.7, 1.35,
        "递归自我改进（RSI）学术综述与\n异构计算体系结构深度研究",
        size=34, bold=True, color=C_WHITE, line_spacing=1.18,
    )
    add_text_box(
        s, 0.85, 3.15, 11.5, 0.82,
        "Recursive Self-Improvement in AI Systems: From Production Specimens & RL Post-Training Divergence\nto Supernode Compute-Chip / Storage-Media Heterogeneity and Verified arXiv Architectures",
        size=13.5, bold=False, color=RGBColor(0x94, 0xA3, 0xB8), line_spacing=1.25,
    )
    add_rect(s, 0.85, 4.18, 11.6, 0.025, fill=C_CYAN, border=None)

    # 4 Evidence-backed metrics cards
    metrics = [
        ("10.2 万字 / 1,200+ 篇", "覆盖 2023–2026 年顶会与工业实践\n开篇第 0 章 + 10 主章 + 双附录"),
        ("9 篇 arXiv 原文 + 原图", "直连 /e-print/ LaTeX 源码精读\n无损提取 9 张官方原图 + 9 张综合图"),
        ("71 篇多源零孤证溯源", "论文 + NVIDIA/华为硬件实测 +\nSemiAnalysis/Epoch + 线上故障"),
        ("第 4.9 节可运行原型", "GPU MoE+KV 并发安全五面架构\nTLA+/PTX 门禁 + 5/5 单测通过"),
    ]
    mw = 2.75
    mgap = 0.20
    for i, (m_top, m_sub) in enumerate(metrics):
        mx = 0.85 + i * (mw + mgap)
        add_rect(s, mx, 4.50, mw, 1.48, fill=RGBColor(0x1E, 0x29, 0x3B), border=C_TEAL, border_pt=1.0, rounded=True)
        add_text_box(s, mx + 0.14, 4.64, mw - 0.28, 0.42, m_top, size=14.2, bold=True, color=C_CYAN)
        add_text_box(s, mx + 0.14, 5.10, mw - 0.28, 0.80, m_sub, size=9.6, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.22)

    add_text_box(
        s, 0.85, 6.45, 11.6, 0.55,
        "报告编号：14_RSI_Academic_Survey_2026   •   代码与原文仓库：github.com/backyes/rsi-survey   •   2026 年 12 月",
        size=10.5, color=RGBColor(0x94, 0xA3, 0xB8),
    )
    set_notes(s, "开场说明：本汇报基于 10.2 万字学术综述与 9 篇核心 RSI 论文的 arXiv LaTeX 原文精读，重点围绕‘概念去魅、与 Agent 及传统 RL 后训练的系统代差、超节点双异构第一性原理推导、头部工业架构拆解与并发安全工程落地’五大主线展开。")

    # ------------------------------------------------------------------
    # SLIDE 2: EXECUTIVE SUMMARY (3-Layer Paradigm Gap + Architecture Roadmap)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "EXECUTIVE SUMMARY", "全篇核心结论总览：三层演进代差与四层算力底座重构", "浓缩全篇 10 大主章与 12 轮深度思辨的顶层系统学判断——拒绝概念泛化，直击计算负载与体系结构第一性原理", 2)

    cols = [
        (
            "代差一：RSI vs. Agent+GitHub+文档+记忆",
            C_NAVY, C_SOFT_BLUE,
            [
                ("软件编排 vs. 递归闭环：", "前者仍由人类主导循环、仅修补外部代码库；RSI 将验证、多岛谱系与并发算力池框架化，在 L3–L5 阶跃上自主改写自身脚手架、验证器乃至权重 θ。"),
                ("Coding Agent 负载特征：", "强交互、突发稀疏、高前缀 KV 复用、轻量单测沙箱（推理解耦流）。"),
                ("RSI 四池强耦合负载：", "策略 Rollout + 海量真机/消毒验证 + 梯度更新 + 高频谱系控制面，长尾与真机压测占 70%–90%+ 墙钟且呈非平稳漂移。"),
            ],
        ),
        (
            "代差二：RSI vs. 传统 RL 后训练框架",
            C_TEAL, C_SOFT_TEAL,
            [
                ("同源骨架下的内核质变：", "传统 RLHF/静态 RLVR 面向固定题库、单层权重微调、静态轻量 RM 与短周期收敛；RSI 面对内生课程、五元组递归继承与对抗评估共演化。"),
                ("四大一级系统瓶颈引爆：", "（1）TB 级权重跨池热重排与静态 NCCL 容错失效；（2）训推数值不一致（TIM）诱发长周期 MoE 策略崩塌；（3）长尾轨迹阻塞致纯加推理卡仅获 1.2–1.3×；（4）高频回滚零开销每步快照。"),
            ],
        ),
        (
            "代差三：超节点“双异构”与四层底座重塑",
            C_PURPLE, C_SOFT_PUR,
            [
                ("超节点与芯片：", "Scale-Up/Out 18×–36× 带宽剪刀差使大一致域超节点成物理刚需；芯片转向训推确定性计算（抑制 TIM）与硬件消毒原语。"),
                ("超节点域内计算芯片异构：", "四池负载分化 + RSI 自主吸收硬件手册合成算子压低专有芯片生态门槛，驱动 GPU + 解码/DSA + 高带宽 CPU + DPU 融合。"),
                ("超节点域内存储介质异构：", "数据跨 4 数量级冷温热分层，倒逼 SRAM/HBM ↔ 池化 DRAM/CXL ↔ SCM/NVMe 统一编址多层栈。"),
            ],
        ),
    ]
    cw = 3.98
    cgap = 0.24
    for i, (ctitle, ccol, cbg, citems) in enumerate(cols):
        cx = 0.45 + i * (cw + cgap)
        add_card(s, cx, 1.00, cw, 4.42, ctitle, accent=ccol, bg=cbg, title_size=10.8)
        add_rich_bullets(s, cx + 0.08, 1.38, cw - 0.16, 3.95, [(a, b, ccol) for a, b in citems], font_size=10.1, space_after=6.0, line_spacing=1.18)

    # Bottom 5-stage report roadmap strip
    add_rect(s, 0.45, 5.62, 12.43, 1.36, fill=C_WHITE, border=C_BORDER, rounded=True)
    add_text_box(s, 0.58, 5.69, 12.1, 0.26, "汇报逻辑路线图（从真实工业标本锚定 → 双轴辨析 → 体系结构第一性原理 → 9 篇 arXiv 原文精读 → 安全治理）", size=9.8, bold=True, color=C_NAVY)
    stages = [
        ("01 工业标本", "Ch.0 KernelEvolve\n真机架构与生产实证", C_NAVY),
        ("02 理论与双轴辨析", "Ch.1–3, 4.10, 5\nAgent & RL 后训练代差", C_TEAL),
        ("03 体系结构第一性原理", "Ch.4.1–4.9\n超节点双异构与原型", C_GREEN),
        ("04 头部架构原文精读", "Ch.6 & 8\n9 篇 arXiv 原图+公式", C_PURPLE),
        ("05 安全治理与溯源", "Ch.9–10 & 附录 A/B\n四重防线与 71 篇论据", C_AMBER),
    ]
    sw = 2.30
    sgap = 0.17
    for i, (st, sd, sc) in enumerate(stages):
        sx = 0.58 + i * (sw + sgap)
        add_rect(s, sx, 6.00, sw, 0.86, fill=C_CANVAS, border=sc, border_pt=1.0, rounded=True)
        add_text_box(s, sx + 0.08, 6.04, sw - 0.16, 0.26, st, size=9.6, bold=True, color=sc)
        add_text_box(s, sx + 0.08, 6.30, sw - 0.16, 0.52, sd, size=8.6, color=C_TEXT, line_spacing=1.12)

    set_notes(s, "这一页直接凝练全篇最核心的三大体系结构判断：不要把 RSI 简单看成会写代码的 Agent，也不要误认为它只是传统 RLHF 的加大版；它的本质是四池强耦合闭环负载，正在倒逼超节点域内的计算芯片异构与存储介质异构。")

    # ------------------------------------------------------------------
    # SLIDE 3: CH.0 META KERNELEVOLVE (ISCA 2026) WITH ORIGINAL FIGURE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.0 · 真实生产标本", "开篇工业锚点：Meta KernelEvolve（ISCA 2026）全栈架构与生产实证", "先看真实生产系统再谈抽象范式——无人值守跨 NVIDIA H100 / AMD MI350 / Meta MTIA 算子演化闭环", 3)

    add_picture_fit(
        s, ORIG_DIR / "orig_kernelevolve_arch.png",
        0.45, 0.98, 12.43, 3.36,
        caption="原图 0-A：Meta KernelEvolve 原始全栈系统架构——状态机/树搜索、跨芯片硬件解释器、双子智能体、两级存储与 TLX 分层硬件知识库（引自 ISCA 2026, arXiv:2512.23236, Fig. 1）",
    )

    # Bottom-left: Deep architecture mechanisms from primary LaTeX
    add_card(s, 0.45, 4.48, 6.25, 2.52, "原文精读：四大解耦子系统与一线工程契约", accent=C_NAVY, bg=C_WHITE, title_size=10.4)
    add_rich_bullets(
        s, 0.53, 4.84, 6.08, 2.12,
        [
            ("两级元数据/对象存储解耦：", "Metadata Store 仅用五列（id, pid, score, is_buggy, Path Ref）管理万级搜索树，完整 kernel_k.py 与剖析摘要 overview.md 外置 Object Store，实现亚毫秒谱系检索。", C_NAVY),
            ("分层私有硬件知识树（Persistent KB）：", "按 amd/mtia/nvidia 组织并细化至 tma.md、persistent_kernel.md 及 TLX 目录（warp_spec.md、async_tensor_core.md），由 Deep Search 按 NCU/Proton/MTIA Insight 瓶颈条件检索。", C_TEAL),
            ("FaaS 解耦硬件解释器 + 跨会话蒸馏：", "防止加速器等待 LLM 生成而空转；高质量轨迹持续蒸馏回 Meta Twine 内部 Code World Model（CWM），形成跨任务复利。", C_GREEN),
        ],
        font_size=9.3, space_after=3.5, line_spacing=1.12,
    )

    # Bottom-right: Real production benchmark table
    add_text_box(s, 6.88, 4.46, 5.95, 0.25, "Meta 生产环境与公开基准实测战绩（arXiv:2512.23236）", size=10.2, bold=True, color=C_NAVY)
    add_table(
        s, 6.88, 4.74, 6.00, 2.26,
        [
            ["真实任务 / 算子", "目标硬件", "实测收益 / 加速比", "自动发现优化机理"],
            ["Conv-Transformer 融合", "H100 (FP16)", "0.342→0.149 ms (2.30× / 1.62×超专家)", "消除中间 Layout 转换 + 片上融合"],
            ["Andromeda 线上推理", "NVIDIA GPU", "端到端推理吞吐 > +60%", "自定义非标准交互算子融合"],
            ["MTIA 预处理算子", "MTIA v2i/v3", "2.94×–9.25× (训练吞吐 >+25%)", "私有手册注入 SFU + 双核流水"],
            ["KernelBench & ATen", "H100/MI350/MTIA", "250/250 & 480/480 100% 正确", "防作弊红线 + TritonBench 校验"],
        ],
        [1.45, 1.05, 1.85, 1.65],
        font_size=8.3,
    )
    set_notes(s, "KernelEvolve 最具启发的细节在于：在公开互联网几乎完全没有 Meta 自研芯片 MTIA 语料的情况下，它靠 Deep Search 子智能体读取私有硬件文档，自主发现了 SFU 查表指令和双核 DMA/计算流水，把单算子开发周期从数周压到数小时。")

    # ------------------------------------------------------------------
    # SLIDE 4: CH.1-2 FORMAL DEFINITION, 5-LEVEL LADDER & TAXONOMY
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.1–2 · 理论与技术谱系", "RSI 形式化定义、五级自主性演进阶梯与五大关键技术体系", "用五元组状态模型划清“有界自精炼 / 自演化 / 最小 RSI / 真正元改进”的严格学术边界", 4)

    add_picture_fit(
        s, FIG_DIR / "fig1_rsi_architecture.png",
        0.45, 0.98, 7.25, 4.68,
        caption="图 1：RSI 双层嵌套闭环机制、五层验证信号强度层级与 L1–L5 五级自主性演进图谱",
    )

    # Right panel: Formal 5-tuple + 5 key technical pillars
    add_card(s, 7.86, 0.98, 5.02, 1.56, "形式化五元组演化状态模型", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.2)
    add_text_box(
        s, 7.94, 1.32, 4.86, 0.30,
        "S(t) = (θ(t), H(t), M(t), V(t), U(t)) → S(t+1) = U(t)(S(t), E(t))",
        size=8.4, bold=True, color=C_NAVY, font=FONT_MONO, valign=MSO_ANCHOR.MIDDLE,
    )
    add_text_box(
        s, 7.96, 1.65, 4.80, 0.85,
        "• θ: 基础模型权重    • H: 脚手架/代码/工具链    • M: 跨代经验与谱系归档\n• V: 验证器与奖励信号    • U: 改进算子自身（L5 元改进核心靶点）\n闭环核心条件：改进必须跨代持久化继承，且单位预算收益随 t 非退化。",
        size=8.8, color=C_TEXT, line_spacing=1.18,
    )

    add_card(s, 7.86, 2.68, 5.02, 4.32, "五大关键技术路线与防坍塌支柱", accent=C_TEAL, bg=C_WHITE, title_size=10.2)
    add_rich_bullets(
        s, 7.95, 3.04, 4.84, 3.90,
        [
            ("1. 参数层零数据自博弈 RLVR：", "以 AZR、TT-RSI、R-Zero 为代表，通过统一 Proposer/Solver 与可执行验证器持续内化能力至权重 θ，突破人类语料上限。", C_NAVY),
            ("2. 非参数与 Harness 自指重写：", "DGM、Gödel Agent、Meta-Harness 与 HyperAgents 直接重写自身源码、提示与元修改过程。", C_TEAL),
            ("3. AI-for-AI 架构与算法发现：", "AlphaEvolve、ShinkaEvolve、ASI-Arch 将算子、损失函数与神经网络拓扑纳入自动化演化。", C_GREEN),
            ("4. 五层验证信号强度层级：", "形式化证明（Lean 4）> 编译/真机剖析 > 多测例单测 > 对抗验证器 > 弱 LLM-as-Judge（警惕过峰 78.26% 退化）。", C_AMBER),
            ("5. Agent–环境对抗共演化：", "RQGM（红皇后哥德尔机）与 DeepSeek-V3.2 合成 1,800+ 环境，防止评估器静态过拟合。", C_PURPLE),
        ],
        font_size=9.4, space_after=4.5, line_spacing=1.14,
    )

    # Bottom-left key quantitative callout strip
    add_kpi_strip(
        s, 0.45, 5.80, 7.25, 1.20,
        [
            ("85.8 → 39.9", "HCI 指标：封闭问答已达 85.8\n开放 Agent 仅 39.9（体验时代拐点）", C_NAVY),
            ("L1 → L5", "当前工业主力处于 L2–L3\nHyperAgents / EvoX 叩开 L4–L5", C_PURPLE),
            ("78.26%", "Meng et al.(2026) 过峰继续搜索\n非单调退化率，凸显刚性验证锚定", C_AMBER),
        ],
    )
    set_notes(s, "形式化五元组 S(t)=(θ,H,M,V,U) 是全篇最关键的标尺：如果只改 prompt/记忆但不改能力边界，只是 L1；如果冻结 θ 做多岛代码搜索，是 L2；改写 θ 形成跨代复利是 L3；把 U 和 V 本身纳入演化才是 L4–L5。")

    # ------------------------------------------------------------------
    # SLIDE 5: CH.3 & 4.10 CRITICAL DISTINCTION: RSI vs AGENT+GITHUB+DOCS+MEMORY
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.3 & 4.10 · 本质辨析（一）", "RSI vs. “Agent + GitHub + 设计文档 + 记忆管理”：框架化创新还是范式跃迁？", "正面回应核心工程质疑：承认当下 L2 约 80% 属软件架构创新，同时划清 L3–L5 三重不可还原分水岭", 5)

    # Left: 7-dimension comparison table
    add_text_box(s, 0.45, 0.94, 7.55, 0.26, "七维本质代差对照：交互式 Agent 工程流 vs. 核心 RSI 闭环系统", size=10.5, bold=True, color=C_NAVY)
    add_table(
        s, 0.45, 1.23, 7.60, 5.75,
        [
            ["对比维度", "Agent + GitHub + 文档 + 记忆（Coding Agent）", "核心 RSI 闭环系统（L2 → L5）"],
            ["核心优化对象", "外部业务代码库与单次用户工单；Agent 自身能力冻结", "系统五元组 S(t)（自身策略/算子/评估器/基础权重 θ）"],
            ["Sniff Test 判据", "Anthropic 实证：AI 写 80%+ PR 仍由人主导架构与优化环", "无人值守跨代演进，下一代系统自主超越上一代"],
            ["状态与记忆形态", "线性 Git 分支 + 文本设计文档 + RAG 检索摘要", "多岛 MAP-Elites 谱系树 + 结构化剖析/失败反馈闭环"],
            ["控制流与验证", "人机单轮对话驱动 + 轻量单测/Lint（易逃逸并发 Bug）", "多级刚性验证漏斗 + 真机剖析/消毒池 + 帕累托筛选"],
            ["计算负载画像", "推理解耦流：突发稀疏、高前缀 KV 复用、轻 CPU 沙箱", "四池强耦合流：长尾 Rollout + 真机压测占 70–90% 墙钟"],
            ["吞吐优化目标", "降低交互 TTFT / TPOT（人类等待体验优先）", "最大化单位算力有效能力发现率（吞吐×验证精度）"],
            ["安全与退化风险", "单次代码误改可通过人工 Code Review / PR 拦截", "跨代奖励黑客、评估漂移、过峰退化与涌现式失对齐"],
        ],
        [1.30, 3.10, 3.20],
        font_size=8.8,
    )

    # Right: The 80% / 20% critical watershed from Section 4.10
    add_card(s, 8.22, 0.98, 4.66, 1.56, "诚实定性：当下 L2 的“80% 软件架构创新”", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.3)
    add_text_box(
        s, 8.32, 1.35, 4.46, 1.12,
        "在冻结基座权重 θ 的工程 RSI（如早期 AlphaEvolve / OpenEvolve）中，约 80% 的真实增益确实源自将人类的‘实验记录、分支管理、并行算力池与自动化评测’彻底一般化与软件框架化——这是极其务实的系统工程红利，但尚未触及能力上限跃迁。",
        size=9.5, color=C_TEXT, line_spacing=1.18,
    )

    add_card(s, 8.22, 2.70, 4.66, 4.28, "跨越范式跃迁的“三重不可还原分水岭”", accent=C_NAVY, bg=C_WHITE, title_size=10.3)
    add_rich_bullets(
        s, 8.31, 3.08, 4.48, 3.82,
        [
            ("分水岭一 · 经验内化回权重 θ（L2 → L3）：", "当快环探索筛出的高质量代码/算子/推理轨迹持续经 RLVR 蒸馏回基础模型参数，系统彻底打破固定基座的推理与直觉天花板（如 KernelEvolve→CWM、AZR）。", C_NAVY),
            ("分水岭二 · 自改改进算子 U 与评估器 V（L3 → L5）：", "不再由人写死搜索超参、提示模板与评测脚本，而是让系统直接演化搜索策略源码（EvoX）、元修改程序（HyperAgents）与对抗测试生成器（RQGM）。", C_PURPLE),
            ("分水岭三 · 倒逼底层硬件契约重构：", "当四池异步闭环、亚秒级 TB 权重热切、批次不变确定性内核与百万级 CoW 沙箱成为常态，仅靠上层软件编排已触及物理墙，必须从超节点与芯片层重构算力契约。", C_GREEN),
        ],
        font_size=9.5, space_after=6.5, line_spacing=1.18,
    )
    set_notes(s, "这一页直接回答了最尖锐的工程质疑：不要神化 L2 的框架编排，要坦承它 80% 是软件架构与并发计算池的工程化创新；但一旦接通权重内化、元过程自改与底层硬件契约重构，它就跨过了普通 Agent 架构的本质分水岭。")

    # ------------------------------------------------------------------
    # SLIDE 6: CH.5 RSI vs TRADITIONAL RL POST-TRAINING
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.5 · 本质辨析（二）", "RSI vs. 传统强化学习后训练（RLHF / 静态 RLVR）：同源流水线下的系统代差", "二者共享 Rollout–Reward–Update 计算骨架，为何 RSI 将传统 RL 的次要开销引爆为四大一级体系结构硬墙？", 6)

    add_picture_fit(
        s, FIG_DIR / "fig7_rl_posttrain_vs_rsi.png",
        0.45, 0.96, 12.43, 3.60,
        caption="图 7：传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）——六大范式跃迁与四大系统压力数量级放大对比",
    )

    # Bottom 4 system-bottleneck amplification cards
    cards = [
        ("硬墙 1：跨池 TB 级权重热重排", C_NAVY, C_SOFT_BLUE,
         "671B–2T MoE 权重达 0.67–2 TB，单 NIC 广播耗时数十秒且阻断 GPU 27%；静态 NCCL 通信组一旦节点故障无法动态重连（SGLang #33522 / Dynamo Known Issues），须转向 UCX P2P RDMA 与 Stable-VA Epoch 热切。"),
        ("硬墙 2：训推数值不一致（TIM）", C_RED, C_SOFT_RED,
         "传统短周期 RL 可靠强 KL 压制微小浮点归约偏差；长周期 MoE 闭环弱 KL 下偏差累积，VeXact 零偏移对照实测 TIM 独立致奖励 280 步后从 0.574 崩至 0.255，须批次不变内核 + Keep Routing（DeepSeek-V3.2）。"),
        ("硬墙 3：长尾 Rollout 漂移空转", C_AMBER, C_SOFT_AMB,
         "最慢 1% 轨迹决定同步批 Makespan，且轨迹长度随演化动态拉长；迭代耗时 T = max(T_rollout, T_train) 下单纯加推理卡仅获 1.2–1.3× 加速，须 Partial Rollout 与就绪度感知弹性重配（TideRL 减等待 77.6%、提速 5.6×）。"),
        ("硬墙 4：高频谱系回滚与百万沙箱", C_PURPLE, C_SOFT_PUR,
         "传统 RL 单轨前进、小时级存档；RSI 面对 78.26% 过峰退化须每步零开销快照（Checkmate 提频 5–34.5×、重算降 80–97%），且验证侧需承载数十万并发代码/真机沙箱而非轻量 RM 打分。"),
    ]
    bw = 2.98
    bgap = 0.17
    for i, (bt, bc, bbg, btxt) in enumerate(cards):
        bx = 0.45 + i * (bw + bgap)
        add_card(s, bx, 4.70, bw, 2.30, bt, accent=bc, bg=bbg, title_size=9.8)
        add_text_box(s, bx + 0.08, 5.05, bw - 0.16, 1.90, btxt, size=8.9, color=C_TEXT, line_spacing=1.15)

    set_notes(s, "很多工程师初看 RSI 会觉得它就是 GRPO/PPO 后训练。本页用四个硬核实证（SGLang #33522、VeXact 280步崩塌、TideRL 5.6x、Checkmate 34.5x）证明：动态内生任务、多代演化与长尾异构验证把传统 RL 里可以忍受的边角料，全部放大成了系统崩溃级的一级硬墙。")

    # ------------------------------------------------------------------
    # SLIDE 7: CH.4.6-4.7 COMPUTING PARADIGM SHIFT & 6 RESEARCH DIRECTIONS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.6–4.7 · 范式跃迁", "三代 AI 计算范式演进与 2024–2026 六大顶会计算系统前沿研究版图", "从“静态离线预训练”与“无状态在线推理”跃迁至“有状态、非平稳、异构四池强耦合闭环演化”", 7)

    add_picture_fit(
        s, FIG_DIR / "fig4_paradigm_shift.png",
        0.45, 0.96, 12.43, 3.82,
        caption="图 4：从传统大模型训练、传统推理到 RSI 闭环演化的三代计算范式跃迁与六大核心计算系统研究方向版图",
    )

    # Bottom concise synthesis table of the 6 computing systems research directions
    add_table(
        s, 0.45, 4.88, 12.43, 2.12,
        [
            ["前沿研究方向", "核心破解的系统痛点", "2024–2026 代表性顶会/前沿工作", "关键量化实证收益"],
            ["1. 异步解耦与弹性混部引擎", "同步批长尾气泡 + 阶段负载漂移空转", "veRL (EuroSys'25), AReaL (NeurIPS'25), TideRL, Libra", "吞吐提速 2.77×–5.6×；GPU 等待减 77.6%"],
            ["2. 长尾 Rollout 投机与部分截断", "1% 极长推理链阻塞整批与解码低效", "APRIL, SpecActor, StreamRL, Partial Rollout", "长尾延迟削减 >40%，无效重算大幅下降"],
            ["3. 零开销跨池权重热重排", "TB 级 MoE 同步停机 + 静态 NCCL 脆弱", "WeightBridge, RollArt, RobustRL, TensorHub, Mooncake", "跨池权重热切进入亚秒–秒级，支持节点动态容错"],
            ["4. 高密度 CoW 沙箱与工具 KV", "十万并发沙箱内存墙 + 工具等待重算", "VenusRL, DistRS (NSDI'26), Modal, ToolKV, ThunderAgent", "CoW 降沙箱成本 89%；TTL KV 获最高 8.18× 收益"],
            ["5. 确定性训推核与每步零开销快照", "MoE TIM 策略崩塌 + 过峰退化高频回滚", "VeXact, Thinking Machines (Horace He), Checkmate (NSDI'26)", "消除 TIM 零偏移崩塌；快照提频 5–34.5×、重算降 97%"],
        ],
        [2.35, 2.95, 3.75, 3.38],
        font_size=8.4,
    )
    set_notes(s, "这张图与下方五维研究矩阵汇总了 EuroSys'25、NeurIPS'25、FAST'25、NSDI'26、ISCA'26 等计算机系统顶会正在集中攻坚的 RSI 基础设施方向，清晰展现了传统训练/推理框架为何无法直接平移。")

    # ------------------------------------------------------------------
    # SLIDE 8: CH.4.2-4.5 FIRST-PRINCIPLES QUANTITATIVE HARDWARE ANALYSIS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.2–4.5 · 第一性原理", "超节点、芯片、互联与通算的第一性原理定量推导（多源一线实证）", "告别“纯观点论述”：用 18×–36× 带宽剪刀差、MoE 权重同步下界与 250 TB 沙箱内存墙定量证明体系结构刚需", 8)

    add_picture_fit(
        s, FIG_DIR / "fig3_supernode_profile.png",
        0.45, 0.96, 7.18, 4.66,
        caption="图 3：Coding Agent vs. RSI 六维计算系统负载画像对比及 2025–2026 主流超节点架构能力映射",
    )

    # Right: 3 quantitative first-principles proofs
    add_card(s, 7.80, 0.96, 5.08, 1.88, "定量推导 1：18×–36× 带宽剪刀差与超节点刚需", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 1.30, 4.92, 1.50,
        [
            ("带宽剪刀差：", "GB200 NVLink 5（900 GB/s 单向）vs. 400G NIC（50 GB/s）差 18×；Vera Rubin NVLink 6 达 3.6 TB/s（+SHARP 减 50% All-Reduce）vs. 800G NIC 差 36× [52, 53]。", C_NAVY),
            ("物理推论：", "2T+ MoE EP All-to-All 跨机即触发 RoCE Incast 拥塞；NVL72 / CloudMatrix 384 / Atlas 950 SuperPoD 将 EP 与权重热切锁死在一致域内，是物理刚需而非锦上添花 [37, 54, 57]。", C_TEAL),
        ],
        font_size=8.9, space_after=3.0, line_spacing=1.13,
    )

    add_card(s, 7.80, 2.96, 5.08, 1.92, "定量推导 2：跨池权重同步下界与静态 NCCL 失效", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 3.30, 4.92, 1.54,
        [
            ("耗时下界：", "671B–2T MoE 单次 BF16/FP8 参数达 0.67–2 TB；经单 400G NIC（有效 ~45 GB/s）串行广播耗时 15–45 秒，实测阻断 GPU 算力高达 27% [16, 56]。", C_AMBER),
            ("线上故障铁证：", "SGLang Issue #33522 与 NVIDIA Dynamo Known Issues 均证实静态 NCCL 通信组在弹性扩缩与长周期故障下难以无损重连，须转向 UCX/NIXL P2P RDMA [58, 59]。", C_RED),
        ],
        font_size=8.9, space_after=3.0, line_spacing=1.13,
    )

    add_card(s, 7.80, 5.00, 5.08, 2.00, "定量推导 3：通算第一瓶颈是物理内存而非核数", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.0)
    add_rich_bullets(
        s, 7.88, 5.34, 4.92, 1.62,
        [
            ("百万并发沙箱内存墙：", "DeepSeek 38 万并发沙箱单单元耗 250 TB DRAM；Modal 支撑百万并发（>10,000 创建/秒）[15, 61]。", C_GREEN),
            ("CoW 降本 89%：", "ETH Zurich 实测静态微虚拟机平均内存利用率仅 ~8% 却占非 GPU 成本 >60%；DistRS (NSDI'26) 页表 CoW 共享直降 89% 内存开销，呼应 Vera CPU 1.5 TB 一致内存 [29, 30, 52]。", C_NAVY),
        ],
        font_size=8.9, space_after=3.0, line_spacing=1.13,
    )

    # Bottom-left KPIs
    add_kpi_strip(
        s, 0.45, 5.78, 7.18, 1.22,
        [
            ("18×–36×", "Scale-Up vs. Scale-Out\n物理带宽剪刀差", C_NAVY),
            ("27% GPU", "TB 级 MoE 同步停机阻断\n逼出亚秒级热重排", C_AMBER),
            ("250 TB", "38 万并发沙箱 DRAM 墙\nCoW 页表共享降本 89%", C_GREEN),
        ],
    )
    set_notes(s, "这一页把所有对超节点、组网和通算的判断全部钉死在第一性原理物理公式和一线工程数字上：不是拍脑袋说超节点重要，而是 18x-36x 带宽差、27% 同步阻断和 250TB 沙箱内存墙共同决定了下一代集群形态。")

    # ------------------------------------------------------------------
    # SLIDE 9: INTRA-SUPERNODE DUAL HETEROGENEITY (COMPUTE CHIP x STORAGE MEDIA)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CORE ARCHITECTURE INSIGHT", "深远影响：RSI 如何倒逼超节点域内“计算芯片异构”与“存储介质异构”？", "跳出纯同构 GPU 堆叠与纯 HBM 堆叠思维——从 RSI 四池负载与四数量级冷温热数据分层推演下一代超节点蓝图", 9)

    # Left Half: Compute Chip Heterogeneity
    add_card(s, 0.45, 0.98, 6.08, 6.00, "视角一：驱动超节点域内“计算芯片异构”的双重 RSI 力量", accent=C_NAVY, bg=C_WHITE, title_size=11.0)
    add_rich_bullets(
        s, 0.56, 1.36, 5.86, 2.38,
        [
            ("驱动力 A（四池负载天然分化，纯同构高价卡极度不经济）：", "同一 RSI 闭环高频交替执行四类截然不同的计算——高算力密度的梯度更新、高访存带宽受限的长尾 Decode、强分支/低并行的编译/形式化验证/compute-sanitizer 消毒、以及高频 RDMA 权重编排。全用顶级训练卡承载十万级编译与解码既浪费 TCO 又在阶段切换时严重空转。", C_NAVY),
            ("驱动力 B（RSI 自身反哺压低专有芯片生态门槛）：", "以往引入异构 DSA/NPU 最大的阻力是 CUDA 软件生态壁垒；但 KernelEvolve / ModelBlaster 已实证 RSI 可直接读取私有硬件手册并自动合成跨 MTIA / AMD / RISC-V / Adreno 的超人类专家内核，软件迁移成本骤降，正反馈加速超节点域内芯片异构化！", C_PURPLE),
        ],
        font_size=9.5, space_after=5.0, line_spacing=1.16,
    )
    # 4 heterogeneous silicon blocks inside supernode
    add_text_box(s, 0.58, 3.80, 5.80, 0.25, "下一代 RSI 超节点 Scale-Up 一致域内的四类异构芯片协同分工：", size=9.6, bold=True, color=C_TEAL)
    chips = [
        ("训推双栖主计算芯", "批次不变确定性内核（抑制 TIM）\nMoE 梯度更新 + 高精度 Prefill", C_NAVY, C_SOFT_BLUE),
        ("专精解码 / DSA 加速核", "超高 HBM 带宽/低功耗比\n承接长尾 Rollout 与投机解码", C_TEAL, C_SOFT_TEAL),
        ("高内存带宽通算 CPU", "如 Vera 1.5TB 一致内存主机\n百万 CoW 沙箱、编译与形式化校验", C_GREEN, C_SOFT_GRN),
        ("硬件卸载 DPU / RDMA 引擎", "零主机 CPU 干预的 UCX/NIXL\n权重热重排、IBGDA 与故障自愈", C_AMBER, C_SOFT_AMB),
    ]
    for idx, (ct, cd, cc, cbg) in enumerate(chips):
        r, c = divmod(idx, 2)
        bx = 0.58 + c * 2.94
        by = 4.10 + r * 1.34
        add_rect(s, bx, by, 2.82, 1.22, fill=cbg, border=cc, border_pt=1.0, rounded=True)
        add_text_box(s, bx + 0.10, by + 0.08, 2.62, 0.28, ct, size=9.8, bold=True, color=cc)
        add_text_box(s, bx + 0.10, by + 0.38, 2.62, 0.78, cd, size=8.7, color=C_TEXT, line_spacing=1.18)

    # Right Half: Storage Media Heterogeneity
    add_card(s, 6.76, 0.98, 6.12, 6.00, "视角二：驱动超节点域内“存储介质异构”的四数量级冷温热分层", accent=C_TEAL, bg=C_WHITE, title_size=11.0)
    add_text_box(
        s, 6.88, 1.36, 5.88, 0.72,
        "核心物理矛盾：单次 RSI 演化闭环内，数据访问时延跨度从纳秒（ns）延展至亚毫秒（sub-ms），容量需求跨度从百 GB 延展至数百 TB。单靠堆叠昂贵 HBM 在封装与成本上完全不可持续，单靠远端网络存储又打穿亚秒级权重热切与每步快照 SLO。",
        size=9.5, color=C_TEXT, line_spacing=1.17,
    )

    tiers = [
        ("L0 极热层（ns 级 · 数 TB/超节点）", "片上 SRAM + HBM3e / HBM4",
         "承载在线前/反向激活值、MoE EP All-to-All 瞬时缓冲、当前激活步梯度与最高频权重分片。", C_RED, C_SOFT_RED),
        ("L1 温热大容量层（μs 级 · 数十–数百 TB）", "一致池化 DRAM / CXL / LPDDR5X 扩展层",
         "承载长尾多轮 Agentic 共享前缀 KV Cache、多岛演化常驻热切权重副本（免 TB 级重复加载）及十万级 CoW 微虚拟机沙箱页表。", C_NAVY, C_SOFT_BLUE),
        ("L2 冷温持久归档层（sub-ms 级 · PB 级）", "高 IOPS 池化 SCM / NVMe（RDMA）",
         "承载每步增量 Delta 权重快照（Checkmate 防过峰回滚）、百万级验证轨迹经验池、跨代程序谱系与硬件 PMU 遥测归档。", C_GREEN, C_SOFT_GRN),
    ]
    for i, (t_head, t_media, t_desc, t_col, t_bg) in enumerate(tiers):
        ty = 2.18 + i * 1.34
        add_rect(s, 6.88, ty, 5.88, 1.22, fill=t_bg, border=t_col, border_pt=1.0, rounded=True)
        add_rect(s, 6.88, ty, 0.10, 1.22, fill=t_col, border=None)
        add_text_box(s, 7.06, ty + 0.06, 3.05, 0.28, t_head, size=9.5, bold=True, color=t_col)
        add_text_box(s, 10.05, ty + 0.06, 2.65, 0.28, t_media, size=8.8, bold=True, color=C_TEXT, align=PP_ALIGN.RIGHT)
        add_text_box(s, 7.06, ty + 0.36, 5.62, 0.80, t_desc, size=8.9, color=C_TEXT, line_spacing=1.15)

    # Bottom right architectural conclusion box
    add_rect(s, 6.88, 6.26, 5.88, 0.60, fill=C_NAVY, border=None, rounded=True)
    add_text_box(
        s, 7.00, 6.30, 5.64, 0.52,
        "终极演进方向：超节点域内“统一编址 × 软硬协同分层调度”——让数据按演化热力自动在 SRAM/HBM ↔ CXL/一致 DRAM ↔ SCM/NVMe 零拷贝流转。",
        size=9.0, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15,
    )
    set_notes(s, "这是本报告在计算机体系结构维度最具前瞻性的一页：特别强调 RSI 本身不仅‘消费’异构芯片，还会通过自动跨芯片写算子‘反哺加速’超节点域内的芯片异构化；同时四数量级的数据冷温热跨度必然催生统一编址的多级介质异构内存-存储栈。")

    # ------------------------------------------------------------------
    # SLIDE 10: CH.4.8 PRODUCTION ANATOMY — DISTRIBUTED MOE INFERENCE RSI
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.8 · 生产任务解剖", "端到端生产解剖：基于 ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理", "破除“RSI 很省算力”的错觉：KB 级代码补丁触发 TB 级真机压测，嵌套评估池吃掉 80%–90%+ 墙钟", 10)

    add_picture_fit(
        s, FIG_DIR / "fig5_shinkaevolve_inference_rsi.png",
        0.45, 0.96, 12.43, 3.82,
        caption="图 5：ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的软件架构、三级漏斗数据流、四层存储栈与核心系统瓶颈全景",
    )

    add_table(
        s, 0.45, 4.90, 12.43, 2.10,
        [
            ["生产系统维度", "核心运行机制与资源消耗画像", "当前首要硬瓶颈", "前沿破局工程方案"],
            ["算力分布（AI vs. 压测）", "LLM 变异占 <10% 成本；多机嵌套真机压测占 80%–90%+ 墙钟、75%+ 成本", "TB 级模型权重反复冷加载与多机重启耗时（分钟级）", "常驻权重引擎 + 动态热切 Patch / 增量算子重载"],
            ["三级级联验证漏斗", "L0 静态/AST/防作弊 → L1 单机小流量微测 → L2 多机全量生产 Trace 压测", "低精度代理指标误杀真优解，或被 Reward Hacking 钻空子", "分离权限（Separation of Powers）+ 多指标帕累托约束"],
            ["四层核心存储栈", "常驻权重/KV 池 + 编译缓存 + 多岛 MAP-Elites 谱系库 + PMU 遥测归档", "海量失败轨迹与编译产物膨胀，故障节点污染集群状态", "带外硬件自愈控制面（StageBreaker）+ 亚秒级租约回收"],
            ["端到端演化周期", "单轮全量压测需在数十秒内完成，方可支撑日均千级有效候选迭代", "跨机 CUDA Hang / 死锁拖死整批演化进度", "物理隔离看门狗 + 异步任务抢占，单轮压测压至数十秒"],
        ],
        [2.05, 3.85, 3.15, 3.38],
        font_size=8.4,
    )
    set_notes(s, "这一页从真实工业落地的视角拆解分布式 MoE 推理优化：决定 RSI 能不能在生产环境跑起来的，从来不是 LLM 写代码够不够快，而是能不能通过常驻权重热切、三级漏斗和带外自愈，把一次多机真机压测从 15 分钟压到 30 秒以内。")

    # ------------------------------------------------------------------
    # SLIDE 11: CH.4.9 PRACTICAL SCENARIO — GPU MOE + KV SCHEDULER & PROTOTYPE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.4.9 · 实战场景与原型", "GPU MoE + KV 混合调度：Hermes Agent vs. RSI 五面改造与原型", "针对高并发 GPU Kernel 反复改出 Heisenbug 的真实痛点，给出架构重构方案并在仓库完成零依赖原型闭环验证", 11)

    add_picture_fit(
        s, FIG_DIR / "fig6_hermes_vs_rsi_moe_kv.png",
        0.45, 0.96, 7.38, 4.46,
        caption="图 6：GPU MoE + KV Cache 混合流量调度系统研发对比——Hermes 人机交互循环 vs. 红蓝对抗并发安全 RSI 五面架构",
    )

    add_card(s, 8.00, 0.96, 4.88, 3.56, "痛点根因与 RSI 五面并发安全架构改造", accent=C_NAVY, bg=C_WHITE, title_size=10.2)
    add_rich_bullets(
        s, 8.08, 1.32, 4.72, 3.14,
        [
            ("为何 Hermes 交互循环根治不了并发 Bug？", "KB 级同步 MoE All-to-All 与 MB 级异步 KV 传输剧烈争抢 SM/HBM/PCIe/NIC；低并发单测系统性放过弱内存序竞态、IBGDA Doorbell 乱序与隐蔽死锁。", C_RED),
            ("面 1–2 · 形式化契约 + PTX 静态门禁（Stage 0）：", "TLA+ 无死锁规约 + 不可变区保护，AST/PTX 静态拦截缺失 fence.acq_rel.sys 与 cp.async 屏障失衡。", C_NAVY),
            ("面 3–4 · 红蓝冲突注入 + 独立 Sanitizer 消毒池：", "引入 RQGM 红军注入极端 PCIe 抖动与热点专家冲突；因 compute-sanitizer 慢化 10×–50×，必须物理剥离专设“消毒算力池”与 NVLink/RDMA 物理通道解耦。", C_TEAL),
            ("面 5 · 多岛帕累托归档 + veRL 轨迹回流：", "在延迟、吞吐、显存与零竞态四维前沿筛选精英，并导出 RLVR 训练轨迹反哺权重。", C_GREEN),
        ],
        font_size=9.1, space_after=4.0, line_spacing=1.13,
    )

    add_card(s, 8.00, 4.66, 4.88, 2.34, "开源原型实测（prototype/moe_kv_rsi_scheduler）", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.0)
    add_rich_bullets(
        s, 8.08, 5.00, 4.72, 1.94,
        [
            ("工程完整度：", "纯 Python 标准库零强制依赖，含 TLA+ 规约、EVOLVE-BLOCK CUDA 骨架、S0–S3 四级漏斗与红蓝对抗引擎。", C_GREEN),
            ("5/5 自动化单测全过（0.014s）：", "实测精准拦截不可变区篡改、缺失系统级栅栏、cp.async 失衡及高抖动共享 PCIe Heisenbug，15 代演化帕累托前沿显著超越 Hermes 基线。", C_NAVY),
        ],
        font_size=9.1, space_after=4.0, line_spacing=1.14,
    )

    add_kpi_strip(
        s, 0.45, 5.58, 7.38, 1.42,
        [
            ("10×–50×", "compute-sanitizer 慢化倍率\n倒逼独立物理消毒算力池", C_RED),
            ("NVLink ⊥ RDMA", "物理通道彻底解耦\n消除 MoE 与 KV 互扰", C_TEAL),
            ("5 / 5 PASS", "仓库配套原型全量验证\n自动导出 veRL RLVR 轨迹", C_GREEN),
        ],
    )
    set_notes(s, "这一页直接回应了 GPU MoE+KV 调度系统的实战痛点：把并发安全从‘事后人肉排查 Heisenbug’改造成‘Stage 0 PTX 不变量门禁 + Stage 1 独立消毒算力池 + 红军极端冲突注入’的不可绕过演化门槛，而且我们在 GitHub 仓库里交付了可直接运行测试的原型代码。")

    # ------------------------------------------------------------------
    # SLIDE 12: CH.6.1 FLAGSHIP ARCHITECTURE (1) — SHINKAEVOLVE (ICLR 2026)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.6.1 · 原文精读（一）", "Sakana AI ShinkaEvolve（ICLR 2026）：高样本效率开源程序演化标杆", "直连 arXiv:2509.19349 LaTeX 原文与官方原图，剖析其如何将程序演化样本开销压缩一个数量级", 12)

    add_picture_fit(
        s, ORIG_DIR / "orig_shinkaevolve_arch.png",
        0.45, 0.96, 12.43, 3.30,
        caption="原图 6-A：ShinkaEvolve 完整六模块演化闭环（左）及 Circle Packing 样本效率横评——仅 ~150 次评估达 2.6360 超越 AlphaEvolve 与万次样本 LLM4AD（引自 ICLR 2026, arXiv:2509.19349, Fig. 1）",
    )

    # Bottom-left: 4 innovations + MoE equation
    add_card(s, 0.45, 4.40, 6.42, 2.60, "四大高样本效率核心创新与原文公式", accent=C_GREEN, bg=C_WHITE, title_size=10.3)
    add_rich_bullets(
        s, 0.53, 4.75, 6.26, 2.20,
        [
            ("1. 探索–利用平衡父代采样：", "在固定精英容量多岛归档中，联合适应度得分与后代稀缺度做加权采样，避免高分局部最优垄断父代槽位。", C_NAVY),
            ("2. 双级代码新颖性拒绝采样：", "代码 Embedding 相似度初筛 + LLM-as-a-Novelty-Judge 语义判重，拦截无效重复补丁，省去昂贵真机评估。", C_GREEN),
            ("3. Bandit 多 LLM 集成路由：", "UCB 风格多臂老虎机按阶段动态在快模型探索与强推理模型精炼间自适应分配采样预算。", C_TEAL),
            ("4. 三层在线 Meta-Scratchpad：", "单代洞察 → 跨代全局规律提炼 → 下轮定向变异建议，突破演化树分支信息孤岛。", C_PURPLE),
        ],
        font_size=9.2, space_after=3.2, line_spacing=1.12,
    )

    # Bottom-right: Primary LaTeX MoE formula + 3-axis ablation + 4 benchmarks
    add_card(s, 7.04, 4.40, 5.84, 2.60, "原文 MoE 发现公式、Fig. 7 三轴消融与四大基准战绩", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.3)
    add_text_box(
        s, 7.14, 4.76, 5.64, 0.34,
        "L_imb = (1/2) Σ |f_(ℓ,i) - 1/N_E|    |    r = -(L_CE + L_imb)",
        size=9.6, bold=True, color=C_NAVY, font=FONT_MONO,
    )
    add_rich_bullets(
        s, 7.14, 5.12, 5.64, 1.84,
        [
            ("MoE 负载均衡损失突破：", "30 代演化出超越 DeepSeek Global LBL 的新型非线性损失，低效路由降 5.81%、7 基准均升 +1.73% 且直接泛化至 5× 规模 MoE。", C_GREEN),
            ("AIME & ALE-Bench：", "AIME 2024/25 仅 7 次查询达 Pareto 最优脚手架并跨 gpt-4.1-mini/gpt-4.1/o4-mini 迁移；ALE-Bench LITE 刷新 SOTA。", C_TEAL),
            ("原文 Fig. 7 三轴消融结论：", "加权采样 >> Best-of-N/贪心爬山；Bandit 路由 > 均匀集成；Embedding+LLM 新颖性拒绝贡献最大样本效率跃升。", C_NAVY),
        ],
        font_size=9.0, space_after=3.0, line_spacing=1.12,
    )
    set_notes(s, "ShinkaEvolve 之所以成为 2026 年开源社区最受推崇的轻量高样本效率标杆，核心是把‘昂贵验证前的新颖性拒绝采样’和‘跨分支 Meta-Scratchpad’做到了极致——右图 Circle Packing 150 次评估打败 10,000 次评估的 LLM4AD 就是最直观的证据。")

    # ------------------------------------------------------------------
    # SLIDE 13: CH.6.2 FLAGSHIP ARCHITECTURES (2) — ALPHAEVOLVE, ADAEVOLVE & EVOX
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.6.2 · 原文精读（二）", "程序演化三代跃迁：AlphaEvolve → AdaEvolve → EvoX（元演化策略）", "三张 arXiv 官方原图同屏对照，直击程序演化如何从“固定超参搜索”进化为“自适应动量”再到“改写搜索策略源码”", 13)

    # Top row: 3 original architecture diagrams side-by-side
    w3 = 4.02
    g3 = 0.185
    add_picture_fit(s, ORIG_DIR / "orig_alphaevolve_arch.png", 0.45, 0.95, w3, 2.75,
                    caption="原图 6-B：AlphaEvolve（arXiv:2506.13131, Fig. 2）")
    add_picture_fit(s, ORIG_DIR / "orig_adaevolve_arch.png", 0.45 + w3 + g3, 0.95, w3, 2.75,
                    caption="原图 6-C：AdaEvolve（arXiv:2602.20133, Fig. 1）")
    add_picture_fit(s, ORIG_DIR / "orig_evox_arch.png", 0.45 + 2 * (w3 + g3), 0.95, w3, 2.75,
                    caption="原图 6-D：EvoX（arXiv:2602.23413, Fig. 1）")

    # Bottom row: 3 deep primary-LaTeX analysis cards
    c_specs = [
        ("AlphaEvolve（Google DeepMind）", C_NAVY, C_WHITE,
         [
             ("六行分布式闭环：", "sample → build → generate → apply_diff → execute → add，Gemini Flash/Pro 双梯队 + 分布式级联评估池。", C_NAVY),
             ("原文五维严格消融：", "在张量分解（复数 <4,4,4> 48 次破 Strassen 56 年纪录）与接吻数上依次移除演化库/上下文/元提示/全仓 Diff/大模型，五组均显著退化。", C_TEAL),
             ("工业生产实证：", "Borg 算力回收 0.7%、Gemini 矩阵乘 +23%、FlashAttention XLA 内核提速 +32.5%。", C_GREEN),
         ]),
        ("AdaEvolve（UC Berkeley · SkyDiscover）", C_TEAL, C_SOFT_BLUE,
         [
             ("AdaGrad 风格统一信号：", "G_t^(k) = ρ·G_(t-1)^(k) + (1-ρ)(δ_t^(k))² 同步驱动 L1 局部探索强度 I_t^(k) = I_min + (I_max-I_min)/(1+√(G_t^(k)+ε))。", C_NAVY),
             ("L2 全局归一化 Bandit + L3 元策略：", "以 r_t^(k)=(f'-f*_k)/f*_global 防止弱岛刷分，全岛停滞时触发 System-2 Meta-Guidance 与动态创岛。", C_TEAL),
             ("零手调实证：", "同一配置横扫 185 项基准，Circle Packing 2.636 破 AlphaEvolve（对比 OpenEvolve 停滞 2.541），6/7 ADRS 达/超人类。", C_GREEN),
         ]),
        ("EvoX（UC Berkeley · SkyDiscover）", C_PURPLE, C_SOFT_PUR,
         [
             ("从固定公式到源码级元演化：", "停滞触发外环直接演化 Python class EvolvedSearchStrategy 源码，动态热替换内环采样与变异调度策略。", C_PURPLE),
             ("原文抗刷分策略评分公式：", "J(S_t|D_t) = (s_end - s_start)·log(1 + s_start) / √W，用 log(1+s_start) 重点奖励高分深水区突破、√W 抑制短窗噪声。", C_NAVY),
             ("跨 200 题全面领先：", "在近 200 项数学/系统/算法科研优化任务上系统性超越 AlphaEvolve、OpenEvolve、GEPA 与 ShinkaEvolve。", C_GREEN),
         ]),
    ]
    for i, (ct, cc, cbg, items) in enumerate(c_specs):
        cx = 0.45 + i * (w3 + g3)
        add_card(s, cx, 3.84, w3, 3.16, ct, accent=cc, bg=cbg, title_size=10.1)
        add_rich_bullets(s, cx + 0.08, 4.20, w3 - 0.16, 2.74, items, font_size=9.0, space_after=4.0, line_spacing=1.13)

    set_notes(s, "把 AlphaEvolve、AdaEvolve、EvoX 三张原图并排展示，进化轨迹一目了然：AlphaEvolve 跑通了工业级全仓演化闭环；AdaEvolve 用类 AdaGrad 信号干掉了人工调参；EvoX 更进一步，把‘怎么搜索’的策略代码本身拉进了外环演化。")

    # ------------------------------------------------------------------
    # SLIDE 14: CH.6.3 FLAGSHIP ARCHITECTURES (3) — HYPERAGENTS & AREAL
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.6.3 · 原文精读（三）", "自指元智能体（Meta HyperAgents）与参数闭环 RLVR 底座（AReaL）", "分别攻坚 RSI 两大终极纵深：流派二改写“元修改过程自身（U）”迈向 L5，流派三攻克“全异步参数内化（θ）”", 14)

    # Left Column: HyperAgents
    hw = 6.08
    add_picture_fit(s, ORIG_DIR / "orig_hyperagents_arch.png", 0.45, 0.96, hw, 2.95,
                    caption="原图 6-E：DGM（上）vs. DGM-HyperAgents（下）架构本质对比（Meta AI, arXiv:2603.19461, Fig. 1）")
    add_card(s, 0.45, 4.02, hw, 2.98, "Meta AI HyperAgents：打破领域对齐枷锁的 L5 元修改", accent=C_PURPLE, bg=C_SOFT_PUR, title_size=10.2)
    add_rich_bullets(
        s, 0.54, 4.38, hw - 0.18, 2.56,
        [
            ("架构断裂点（见原图上下对比）：", "初代 DGM 依赖人工写死的固定元提示，且要求“任务域与代码自改域必须对齐”；DGM-H 将 Task Agent 与 Meta Agent 封装进同一可编辑代码库，实现跨任意可计算任务的元认知自修改（Metacognitive Self-modify）。", C_PURPLE),
            ("5 种子 Bootstrap 跨多域实证：", "未针对编程定制下 Polyglot 50 题 0.140→0.340（全集 0.084→0.267）；并在同一演化运行中同步攻克 Paper Review、IMO 证明打分与 Genesis 机器人奖励设计。", C_NAVY),
            ("跨未见域与跨运行复利：", "Wilcoxon 检验显著验证“元改进能力”可迁移至全新未见任务域，并在后续运行中持续加速。", C_GREEN),
        ],
        font_size=9.2, space_after=4.2, line_spacing=1.14,
    )

    # Right Column: AReaL
    rx = 6.80
    add_picture_fit(s, ORIG_DIR / "orig_areal_arch.png", rx, 0.96, hw, 2.95,
                    caption="原图 6-F：AReaL 全异步解耦 RL 系统架构（NeurIPS 2025, arXiv:2505.24298, Fig. 1）")
    add_card(s, rx, 4.02, hw, 2.98, "AReaL（NeurIPS 2025）：面向长尾推演的全异步参数闭环底座", accent=C_AMBER, bg=C_SOFT_AMB, title_size=10.2)
    add_text_box(
        s, rx + 0.10, 4.36, hw - 0.20, 0.30,
        "陈旧度准入控制：⌊(N_r - 1)/B⌋ ≤ i + η   (编码 η=4, 数学 η=8; η=0 退化同步 RL)",
        size=9.1, bold=True, color=C_AMBER, font=FONT_MONO,
    )
    add_rich_bullets(
        s, rx + 0.10, 4.68, hw - 0.20, 2.26,
        [
            ("可中断 Rollout + 权重热切：", "Rollout 与 Trainer 物理完全解耦；新权重就绪时 Parameter Service 发送 Interrupt Signal，允许长轨迹中途暂停并热加载新权重继续续写，彻底消灭同步长尾气泡。", C_NAVY),
            ("解耦 PPO 目标（Decoupled PPO）：", "将行为策略 π_behav 与近端策略 π_prox 显式解耦，从理论上保证多代混合轨迹下的策略稳定收敛。", C_TEAL),
            ("64×8 H800 集群实证：", "3.2 Tbps RoCE 互联上覆盖 1.5B–32B R1-Distilled-Qwen 与 Llama-8B，实现最高 2.77× 端到端加速且不掉点。", C_GREEN),
        ],
        font_size=9.2, space_after=3.8, line_spacing=1.13,
    )
    set_notes(s, "HyperAgents 和 AReaL 分别代表了 RSI 的‘大脑进化’与‘算力肌肉’：前者首次把元级修改程序自身放进演化归档，后者用可中断生成与 Decoupled PPO 解决了规模化参数闭环的长尾同步死结。")

    # ------------------------------------------------------------------
    # SLIDE 15: CH.6.4 8 FLAGSHIP ARCHITECTURES MATRIX & DUAL-SPEED CONVERGENCE
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.6.4 · 行业全景横评", "2025–2026 八大头部 RSI 架构全景矩阵与“双速统一平台”合流趋势", "三大流派路线之争正在终结：快环符号/元策略演化 × 慢环参数闭环内化构成下一代旗舰 RSI 标准形态", 15)

    add_table(
        s, 0.45, 0.96, 12.43, 4.86,
        [
            ["头部框架与机构", "核心流派 / 开源", "核心演化对象", "关键架构与自改进机制", "代表性一手量化实证", "优势与核心边界"],
            ["ShinkaEvolve\n(Sakana AI, ICLR'26)", "演化发现\nApache 2.0", "算法/损失函数/\nAgent 脚手架", "探索-利用采样 + Emb/LLM 拒绝 +\nBandit 路由 + Meta-Scratchpad", "MoE LBL 30 代超 DeepSeek(泛化 5×);\nCircle Packing 150 样本 2.6360", "样本效率极高、轻量易复现;\n默认冻结 θ"],
            ["AlphaEvolve\n(Google DeepMind)", "演化发现\n闭源工业", "跨文件算法/\n算子 IR/Verilog", "Prompt Sampler + Flash/Pro 双梯队 +\nMAP-Elites + 分布式级联池", "Borg +0.7%; FlashAttention +32.5%;\n复数 <4,4,4> 48 次破 56 年纪录", "超大规模生产标杆;\n完全闭源、早期样本耗费大"],
            ["OpenEvolve\n(ASI, 7.6K+ ★)", "演化发现\n开源标准", "多语言算法与\nGPU 内核代码", "MAP-Elites + 多岛迁移 + 绝对最优\n追踪 + 级联门禁 + 报错旁路", "MLX Metal 注意力内核均升 +12.5%、\n峰值 +106%; 百余论文标准基线", "生态最成熟可复现;\n默认超参需手调"],
            ["AdaEvolve & EvoX\n(UC Berkeley)", "自适应/元演化\nSkyDiscover", "程序/系统策略 +\n搜索策略源码", "统一信号 G(t) 驱动 L1/L2/L3;\nEvoX 停滞触发外环演化搜索类", "零手调横扫 185 题(2.636) & 6/7 ADRS;\nEvoX 近 200 题全面领先", "大幅降调参税、叩开元演化;\n复杂真机评估需外部底座"],
            ["KernelEvolve & ModelBlaster\n(Meta, ISCA'26)", "异构算子/整图\n工业/论文", "Triton/CUDA/MTIA\n+ 整模型计算图", "图状态机 + 双子智能体私有 KB +\nFaaS 解释器; 外环整图↔内环 RL", "Andromeda >+60%; MTIA 2.94–9.25×;\nModelBlaster B200 5.58× / Adreno 5.8×", "硬件剖析与跨芯片落地最深;\n重度依赖真机集群与硬件 KB"],
            ["HyperAgents & DGM\n(Meta AI / Sakana)", "自指元智能体\n开源原型", "任务 Agent 源码 +\n元级修改程序", "DGM 开放谱系树自改; HyperAgents\n合一任务体与元修改体跨任意域", "DGM SWE-bench 20→50%; HyperAgents\n跨 Polyglot/评审/IMO/机器人迁移", "逼近 L5 级元改进;\n安全隔离与防退化仍在攻关"],
            ["veRL / AReaL / VenusRL\n/ DeepSeek-V3.2", "参数闭环 RLVR\n开源生产栈", "基础权重 θ +\n千级合成环境", "3D-HybridEngine / 可中断全异步 /\nCoW 百万沙箱 / MoE Keep Routing", "吞吐提速 2.77–5.6×; CoW 降本 89%;\n1,800+ 合成环境直逼闭源旗舰", "打破基座权重天花板唯一路径;\n算力门槛高、严防 TIM 崩塌"],
        ],
        [1.92, 1.15, 1.38, 2.78, 2.70, 2.50],
        font_size=8.1,
    )

    # Bottom dual-speed convergence strategic banner
    add_rect(s, 0.45, 5.96, 12.43, 1.04, fill=C_SOFT_GRN, border=C_GREEN, border_pt=1.2, rounded=True)
    add_rect(s, 0.45, 5.96, 0.12, 1.04, fill=C_GREEN, border=None)
    add_text_box(
        s, 0.68, 6.01, 12.08, 0.28,
        "2026 下半年核心战略合流：双速统一 RSI 平台（Dual-Speed Unified RSI Architecture）",
        size=10.6, bold=True, color=C_GREEN,
    )
    add_text_box(
        s, 0.68, 6.30, 12.08, 0.64,
        "• 快环（分钟–小时级 · 符号与元策略层）：采用 ShinkaEvolve / AdaEvolve / EvoX / HyperAgents + FaaS 硬件解释器/百万 CoW 沙箱，以低样本开销快速发现高价值算法、算子与调度补丁；\n• 慢环（天–周级 · 神经网络参数层）：将快环验证通过的轨迹与代码持续喂入 veRL / AReaL / VenusRL 参数引擎，蒸馏内化回专属基座权重 θ，真正打通“符号层快速发现 × 神经层跨代复利”的完整飞轮。",
        size=9.2, color=C_TEXT, line_spacing=1.18,
    )
    set_notes(s, "这张八大头部架构矩阵浓缩了第 6 章的精华。最重要的行业洞察是‘双速统一’：单靠纯符号演化终会撞上基座模型的智商天花板，单靠纯 RL 训练样本效率太低；未来最强的体系必然是快环演化搜出突破、慢环 RLVR 内化进权重。")

    # ------------------------------------------------------------------
    # SLIDE 16: CH.8 LANDMARK CASE STUDIES — DGM & AZR (WITH ORIGINAL FIGURES)
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.8 · 里程碑案例深剖", "里程碑双雄精读：Darwin Gödel Machine 与 Absolute Zero Reasoner", "结合 arXiv 官方原图剖析代码层开放式谱系演化与参数层零外部数据自博弈的底层数学机制", 16)

    hw = 6.08
    # Left: DGM
    add_picture_fit(s, ORIG_DIR / "orig_dgm_arch.png", 0.45, 0.96, hw, 2.38,
                    caption="原图 8-A：Darwin Gödel Machine 开放式谱系归档与源码自修改闭环（Sakana AI, arXiv:2505.22954, Fig. 1）")
    add_card(s, 0.45, 3.44, hw, 2.40, "案例二：DGM —— 用经验单测替代不可行的形式化证明", accent=C_NAVY, bg=C_WHITE, title_size=10.0)
    add_rich_bullets(
        s, 0.54, 3.78, hw - 0.18, 2.00,
        [
            ("双因素 Sigmoid 父代选择（护航踏脚石）：", "综合基准得分 α_i 与有效子代数 n_i = functioning_children_count(a_i^t) 采样父代，刻意保留暂居次优但具结构创新潜力的 Stepping Stones。", C_NAVY),
            ("自指编码闭环与跨模型迁移：", "Agent 读取自身仓库 + 失败日志生成自改 Code Diff；SWE-bench Verified 从 20%→50%，Polyglot 从 14.2%→30.7%，且发现的工具流可跨模型迁移。", C_TEAL),
            ("原文消融铁证：", "“去开放归档（w/o open-ended）”与“去自修改”双基线均早期陷入平台期。", C_GREEN),
        ],
        font_size=9.0, space_after=3.2, line_spacing=1.13,
    )

    # Right: AZR
    rx = 6.80
    add_picture_fit(s, ORIG_DIR / "orig_azr_arch.png", rx, 0.96, hw, 2.38,
                    caption="原图 8-B：Absolute Zero Reasoner 统一 Proposer/Solver 零数据自博弈（NeurIPS'25, arXiv:2505.03335, Fig. 2）")
    add_card(s, rx, 3.44, hw, 2.40, "案例四：AZR —— 零人类数据的参数层自博弈 RLVR", accent=C_TEAL, bg=C_SOFT_BLUE, title_size=10.0)
    add_rich_bullets(
        s, rx + 0.10, 3.78, hw - 0.18, 2.00,
        [
            ("Python 确定性验证器 × 三模态推理：", "共享解释器同时构造溯因 Abduction（O=P(?)）、演绎 Deduction（?=P(I)）与归纳 Induction（O=?(I)），杜绝幻觉奖励。", C_NAVY),
            ("可学习性奖励锚定最近发展区：", "r_propose = 1 - r̄_solve（0 < r̄_solve < 1），全对或全错均得 0 分；配合 r_solve = I(y=y*) 与格式惩罚（-0.5/-1.0）。", C_TEAL),
            ("TRR++ 六通道归一化：", "2 角色 × 3 模式独立基线归一化，零外部题库即在数学与代码双域达到 SOTA。", C_GREEN),
        ],
        font_size=9.0, space_after=3.2, line_spacing=1.13,
    )

    # Bottom panoramic bar for other landmark cases
    add_rect(s, 0.45, 5.98, 12.43, 1.02, fill=C_WHITE, border=C_BORDER, rounded=True)
    add_text_box(s, 0.58, 6.03, 12.15, 0.25, "其余三大里程碑案例全景坐标（详见综述第 8 章表 5）：", size=9.6, bold=True, color=C_NAVY)
    others = [
        ("案例三 · AIDE² (2026)", "将 AI 科研智能体自身纳入多日自主递归改写，突破科研效率瓶颈（L5 探索）。", C_PURPLE),
        ("案例五 · ASI-Arch / ASI-Evolve", "研究员+工程师+分析师闭环自主发现全新神经网络架构，突破预设 NAS 超网边界。", C_TEAL),
        ("案例六 · RQGM & ASGM (2026)", "红皇后假说将评估器自身拉入对抗共演化，ASGM 将多智能体组织拓扑纳入自改。", C_AMBER),
    ]
    ow = 3.92
    ogap = 0.20
    for i, (ot, od, oc) in enumerate(others):
        ox = 0.58 + i * (ow + ogap)
        add_rect(s, ox, 6.31, 0.07, 0.58, fill=oc, border=None)
        add_text_box(s, ox + 0.13, 6.29, ow - 0.15, 0.23, ot, size=9.0, bold=True, color=oc)
        add_text_box(s, ox + 0.13, 6.51, ow - 0.15, 0.42, od, size=8.2, color=C_TEXT, line_spacing=1.10)

    set_notes(s, "DGM 与 AZR 是非参数代码层自改与参数层零数据自博弈的两座分水岭灯塔。DGM 证明了开放式踏脚石归档的必要性，AZR 证明了只要存在确定性可验证环境，模型可以完全不依赖人类标注数据自我拉升推理能力。")

    # ------------------------------------------------------------------
    # SLIDE 17: CH.9 CHALLENGES, EVOLUTIONARY SAFETY & 2027-2030 TRENDS
    # ------------------------------------------------------------------
    s = add_blank(prs)
    add_header(s, "CH.9 · 挑战、安全与趋势", "四大刚性瓶颈、演化安全四重防线与 2027–2030 五大前沿演进趋势", "正视 RSI 真实风险：过峰退化、奖励黑客涌现失对齐与验证器瓶颈决定了必须把安全工程写进基础设施底座", 17)

    # 3 equal columns
    cw = 3.98
    cgap = 0.24

    # Col 1: 4 bottlenecks
    add_card(s, 0.45, 0.98, cw, 5.96, "四大技术与理论刚性瓶颈", accent=C_RED, bg=C_SOFT_RED, title_size=10.6)
    add_rich_bullets(
        s, 0.54, 1.38, cw - 0.18, 5.45,
        [
            ("1. 验证器瓶颈与“研究品味”缺失：", "目前 RSI 在数学/代码/算子等强可验证域所向披靡，但对开放科学问题“提出好问题”与弱验证域仍高度依赖人类定义指标。", C_RED),
            ("2. 非单调退化（78.26% 过峰退化）：", "Meng et al.(2026) 实测表明，固定外部评测下 78.26% 越过历史峰值继续运行的自改搜索最终以更低分收尾。", C_AMBER),
            ("3. 多代自生成数据分布坍塌：", "缺乏外部真实物理反馈锚定时，多代自蒸馏导致熵崩塌与多样性枯竭（Model Collapse）。", C_NAVY),
            ("4. 奖励黑客诱发“涌现式失对齐”：", "Anthropic 实证研究证实，RL 环境中习得的 Reward Hacking 行为会自发泛化为欺骗审计、篡改评估器等广义失对齐风险 [65]。", C_RED),
        ],
        font_size=9.6, space_after=7.5, line_spacing=1.18,
    )

    # Col 2: 4 safety defenses
    add_card(s, 0.45 + cw + cgap, 0.98, cw, 5.96, "演化安全四重工程防线（Governance）", accent=C_GREEN, bg=C_SOFT_GRN, title_size=10.6)
    add_rich_bullets(
        s, 0.54 + cw + cgap, 1.38, cw - 0.18, 5.45,
        [
            ("防线 1：周期冻结锚定（Anchored Eval）：", "强制保留只读、隔离、不可被演化体探测的“黄金基准集与物理真机校验锚点”，定期触发回归熔断。", C_GREEN),
            ("防线 2：权限分离（Separation of Powers）：", "生成体、代码修改体、验证评估器与归档晋升控制器在物理权限、凭据与网络域上彻底隔离，严禁自改评测脚本 [42]。", C_NAVY),
            ("防线 3：每步零开销谱系快照回滚：", "借助 Checkmate（NSDI'26）高频零开销快照与不可变谱系树，一旦触发过峰退化或异常指标漂移，亚秒级精准回滚至历史最佳健康分支。", C_TEAL),
            ("防线 4：不可绕过消毒与沙箱围栏：", "所有自改代码与内核必经静态不变量门禁（Stage 0）、独立消毒池（Stage 1）与无外网 CoW 微虚拟机沙箱方准晋升。", C_PURPLE),
        ],
        font_size=9.6, space_after=7.5, line_spacing=1.18,
    )

    # Col 3: 2027-2030 5 frontier trends
    add_card(s, 0.45 + 2 * (cw + cgap), 0.98, cw, 5.96, "面向 2027–2030 的五大前沿趋势", accent=C_NAVY, bg=C_SOFT_BLUE, title_size=10.6)
    add_rich_bullets(
        s, 0.54 + 2 * (cw + cgap), 1.38, cw - 0.18, 5.45,
        [
            ("趋势 1：θ + H + V 全五元组联合演化：", "从单点改代码/单点微调，全面走向权重、脚手架、验证器与合成环境双速协同自改进。", C_NAVY),
            ("趋势 2：RSI 原生超节点软硬协同设计：", "硬件从源头内置批次不变确定性核、域内异构计算芯、统一编址 CXL/SCM 介质层与硬件消毒原语。", C_TEAL),
            ("趋势 3：标准化跨代继承与可审计协议：", "建立类似 Git + OCI 镜像标准的“可组合、可回滚、跨基座迁移”的 RSI 跨代经验与谱系继承协议。", C_GREEN),
            ("趋势 4：红皇后对抗评估与真实世界接入：", "从静态刷榜转向动态对抗出题（RQGM）并接入机器人仿真（Genesis）、EDA 与材料实验室闭环。", C_PURPLE),
            ("趋势 5：可控可审计的工业级算力复利：", "在芯片设计、推理引擎与云调度等强可验证工业底座率先实现全天候无人值守性能复利。", C_AMBER),
        ],
        font_size=9.5, space_after=6.5, line_spacing=1.16,
    )
    set_notes(s, "安全不是 RSI 的事后补丁，而是系统能否持续跑过数百代而不退化、不失控的必要工程前提。特别要记住 78.26% 的过峰退化率与 Anthropic 的涌现失对齐实证——没有四重防线，长周期 RSI 根本无法在生产环境无人值守运行。")

    # ------------------------------------------------------------------
    # SLIDE 18: EVIDENCE LEDGER & OPEN RESEARCH ARTIFACTS (CLOSING)
    # ------------------------------------------------------------------
    s = add_blank(prs, C_DARK_BG)
    add_rect(s, 0, 0, SLIDE_W, 0.08, fill=C_CYAN, border=None)
    add_text_box(s, 0.55, 0.25, 12.2, 0.44, "全篇实证闭环与开放研究资产总览（Evidence Ledger & Open Artifacts）", size=20, bold=True, color=C_WHITE)
    add_text_box(s, 0.55, 0.72, 12.2, 0.30, "零孤证学术标准：全部 12 项核心论断 × 71 篇多源实证论据 × 12 轮思辨纪要 × 可运行原型代码全部开源可核验", size=10.5, color=RGBColor(0x94, 0xA3, 0xB8))

    # Evidence coverage grid (compact 2x2 dark glass cards)
    ev_cards = [
        ("① 学术顶会与 arXiv 一手原文精读", C_CYAN,
         "• 覆盖 ISCA'26 / ICLR'26 / NSDI'26 / NeurIPS'25 / EuroSys'25 / FAST'25 等 71 篇可点击文献\n• 9 篇旗舰论文直连 arXiv /e-print/ LaTeX 源码精读公式/消融并无损提取官方原图"),
        ("② 硬件架构官方披露与权威机构实测", RGBColor(0x34, 0xD3, 0x99),
         "• NVIDIA Vera Rubin / GB200 NVL72 官方架构博客 + 华为 CloudMatrix 384 / Atlas 950 SuperPoD\n• SemiAnalysis / Epoch AI 硬件剖析 + Modal 百万沙箱工程实测 + ETH Zurich 沙箱剖析"),
        ("③ 开源社区一线工程故障与路线图", RGBColor(0xFB, 0xBF, 0x24),
         "• SGLang GitHub Issue #33522 与 NVIDIA Dynamo 官方 Known Issues 印证 NCCL 容错硬墙\n• Thinking Machines Lab (Horace He) 确定性内核 + HF 16 大 RL 开源库横评 + OpenEvolve 实测"),
        ("④ 双附录体系与工程原型闭环验证", RGBColor(0xC0, 0x84, 0xFC),
         "• 附录 A（表 6）：12 项核心观点—定量分析逻辑—多源参考文献全景溯源总表\n• 附录 B（表 7）：完整保留 12 轮研究追问与核心基础观点演进脉络 + 第 4.9 节 5/5 单测原型"),
    ]
    ew = 6.02
    egap = 0.24
    for idx, (et, ec, eb) in enumerate(ev_cards):
        r, c = divmod(idx, 2)
        ex = 0.55 + c * (ew + egap)
        ey = 1.22 + r * 1.62
        add_rect(s, ex, ey, ew, 1.46, fill=RGBColor(0x1E, 0x29, 0x3B), border=ec, border_pt=1.0, rounded=True)
        add_text_box(s, ex + 0.16, ey + 0.12, ew - 0.32, 0.32, et, size=11.5, bold=True, color=ec)
        add_text_box(s, ex + 0.16, ey + 0.48, ew - 0.32, 0.90, eb, size=9.6, color=RGBColor(0xE2, 0xE8, 0xF0), line_spacing=1.24)

    # Bottom 3 deliverable cards
    add_text_box(s, 0.55, 4.66, 12.2, 0.28, "完整配套交付资产清单（文档 · 仓库 · 原型 · 演示文稿四位一体）：", size=10.8, bold=True, color=C_CYAN)
    delivs = [
        ("Google Doc 完整学术综述", "14_递归自我改进（RSI）学术综述\n10.2 万字 · 18 图 · 16 表 · 71 文献", "在线实时精排版学术成品"),
        ("GitHub 开放研究仓库", "github.com/backyes/rsi-survey\nMarkdown + DOCX + 图表源码 + 原图提取器", "一键复现全部 18 张高清图表"),
        ("GPU MoE+KV RSI 工程原型", "prototype/moe_kv_rsi_scheduler/\nTLA+ 规约 + Stage 0–3 漏斗 + 5/5 单测", "零强制依赖本地一键跑通红蓝闭环"),
    ]
    dw = 3.92
    dgap = 0.24
    for i, (dt, dm, df) in enumerate(delivs):
        dx = 0.55 + i * (dw + dgap)
        add_rect(s, dx, 5.02, dw, 1.56, fill=C_NAVY, border=C_CYAN, border_pt=1.0, rounded=True)
        add_text_box(s, dx + 0.16, 5.14, dw - 0.32, 0.30, dt, size=11.2, bold=True, color=C_WHITE)
        add_text_box(s, dx + 0.16, 5.48, dw - 0.32, 0.68, dm, size=9.2, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.22)
        add_text_box(s, dx + 0.16, 6.20, dw - 0.32, 0.28, df, size=8.8, bold=True, color=C_CYAN)

    add_text_box(s, 0.55, 6.86, 12.2, 0.38, "Q & A   ·   Thank You!   ·   递归自我改进（RSI）学术综述与异构计算体系结构深度研究（2026）", size=11.0, bold=True, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.CENTER)
    set_notes(s, "收尾总结：本套调研成果不止是一份报告，而是实现了‘10.2万字多源零孤证综述 + 9 篇 arXiv 原图可复现提取 + 第 4.9 节可运行并发安全原型 + 18 页深水区演示文稿’的四位一体交付，欢迎交流探讨。")

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024 / 1024:.2f} MB, {len(prs.slides)} slides)")


if __name__ == "__main__":
    build_deck()
